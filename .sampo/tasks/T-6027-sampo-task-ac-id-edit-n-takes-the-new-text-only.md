---
id: T-6027
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-22T23:46:15Z
updated: 2026-11-23T00:33:25Z
asked: derived
builder_model: haiku
base: 3b117b65bfcea407ce55c8543cb9bd403797771a
base_tree: 4fd247fbc68b4dc11441ab3a4b57e09d07351064
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-22T23:50:24Z
plan0_scope: []
builder_returned: 2026-11-22T23:54:56Z
pilot_for: 2026-11-22T23:54:56Z
reviewed_tip: 3030cd435246b720218620681c96adb8fce2bf7b
ptier: small
ptier_why: claimed S
accepted_tip: 3030cd435246b720218620681c96adb8fce2bf7b
accepted_at: 1795391722.5
review_tree: 03752e02e7e7
pilot_done_for: 2026-11-22T23:54:56Z
pilot_done_tip: 3030cd435246b720218620681c96adb8fce2bf7b
pilot_outcome: exception
lane_stop: merged 2026-11-23T00:10:24Z
verified: strong
unproven: [docs, meaning]
---
# Sampo task ac ID edit N takes the new text only as --text: a positional text after N…
## Raw request
> sampo task ac ID edit N takes the new text only as --text: a positional text after N fails with 'unrecognized arguments' (and 'edit "N text"' says criterion number expected); accept the positional text, as 'ac add' does — cost the lead 3 calls on T-5707
## Interpretation
`sampo task ac ID edit N "text"` fails with 'unrecognized arguments' (the text goes only through --text), and `edit "N text"` says 'criterion number expected'; `ac add` takes positional text, so the asymmetry cost the lead 3 calls on T-5707. Reading 1 (chosen): edit accepts the new text positionally after N (and keeps --text/--verify); a 'text :: cmd' form splits into text and verify as ac add does. Reading 2: better error message only; ruled out, the positional form is what both the lead and builders type.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo task ac ID edit N "new text" edits criterion N's text, "new text :: cmd" also sets its verify command, and --text/--verify keep working — verify with `python3 plugin/tests/run.py test_cli -k AcEdit`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the ac subparser's positional `arg` and add's 'text :: cmd' split; let edit take nargs='*' after N and join them as the text, split on ' :: ' into text and verify. 2) A new `ac set` verb. fails if: a second verb for the same edit. 3) Do less: only the error names --text. fails if: the next call still fails. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: positional text, positional 'text :: cmd', the old --text form; find the module that tests `task ac` (grep in plugin/tests) and fix the criterion's verify with sampo task ac ID edit 1 --verify if it is not test_cli
2. [x] parse edit's positional text in cli.py's task ac handler
## Resume here
## Docs impact
docs/map/guide-1.md (the ac edit usage in R1-R4)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cli -k AcEdit` → ✗ exit 1 · Ran 5 tests in 6.8s (1 jobs, 16 at a time; slowest: AcEdit 1s; cpu 5.0 s) / FAILED (1 classes: test_cli.AcEdit) [ran] [tree 345a357bea71] [world c30dcdb9a4] (2026-11-22T23:51:40Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k AcEdit` → ✗ exit 1 · Ran 5 tests in 2.7s (1 jobs, 16 at a time; slowest: AcEdit 1s; cpu 1.6 s) / FAILED (1 classes: test_cli.AcEdit) [ran] [tree bcbc2e964664] [world c30dcdb9a4] (2026-11-22T23:52:11Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k AcEdit` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: AcEdit 1s; cpu 1.6 s) / OK [ran] [tree d6551b6f4881] [world c30dcdb9a4] (2026-11-22T23:52:22Z)
- `python3 plugin/tests/run.py test_cli -k AcEdit` → ✗ exit 1 · Ran 5 tests in 9.5s (1 jobs, 16 at a time; slowest: AcEdit 1s; cpu 6.3 s) / FAILED (1 classes: test_cli.AcEdit) (start tree + this task's tests) [ran] [tree d6551b6f4881] [world c30dcdb9a4] (2026-11-22T23:53:14Z)
- `python3 plugin/tests/run.py test_cli -k AcEdit` → exit 0 · Ran 5 tests in 2.6s (1 jobs, 16 at a time; slowest: AcEdit 1s; cpu 1.7 s) / OK [ran] [tree d6551b6f4881] [world c30dcdb9a4] (2026-11-22T23:53:14Z)
- (audit intent) `lead read of the 13-line cli.py diff + builder's tests (AcEdit 5, test_guard -k task_ac_edit, cli_ergonomics)` → positional text after N edits; 'text :: cmd' sets verify; --text/--verify unchanged; both-forms refused [tree 03752e02e7e7] (2026-11-22T23:55:21Z)
- (audit adversary) `lead read of the 13-line cli.py diff + builder's tests (AcEdit 5, test_guard -k task_ac_edit, cli_ergonomics)` → argv words become criterion text through the same split_verify and mutate path as --text; extra words on other actions refused before any write [tree 03752e02e7e7] (2026-11-22T23:55:21Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k AcEdit` → exit 0 · Ran 5 tests in 3.1s (1 jobs, 16 at a time; slowest: AcEdit 1s; cpu 1.6 s) / OK [ran] [tree e3e08150aac9] [world c30dcdb9a4] (2026-11-23T00:11:56Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3030cd435)` → as recorded before the merge, after lane tip 3030cd435 [tree e3e08150aac9] (2026-11-23T00:11:56Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3030cd435)` → as recorded before the merge, after lane tip 3030cd435 [tree e3e08150aac9] (2026-11-23T00:11:56Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3030cd435)` → as recorded before the merge, after lane tip 3030cd435 [tree e3e08150aac9] (2026-11-23T00:11:56Z)
## Log
- 2026-11-22T23:46:15Z created
- 2026-11-22T23:49:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6027.builder.md
- 2026-11-22T23:50:24Z focused
- 2026-11-22T23:50:24Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-22T23:54:57Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T23:57:46Z lane pilot: fm audit run: no verdict for self (no '## <lens>: ok | changes needed' section in its reply (ended: ... text`. It appears to error rather than misassign, but I did not confirm it. ## self: changes needed))
- 2026-11-23T00:10:24Z merged worktree-agent-a64051b333b1bca55 in merge train
- 2026-11-23T00:12:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T00:12:20Z done
- 2026-11-23T00:12:20Z land: close commit pending
- 2026-11-23T00:33:24Z committed 321bfb5dd (1 file)
- 2026-11-23T00:33:25Z land: close committed
- 2026-11-23T00:33:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a64051b333b1bca55
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5599 [PERFORMANCE M, done, 3 steps] Multi-id verbs: `sampo task show IDS --section X` and `sampo task ls IDS` take several… — lesson: A verb that takes several ids mus…
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- T-5584 [FEATURE M, planned, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: `sampo task ac ID edit N "TEXT"` takes the new criterion text after its number, as `ac add` does, instead of failing with unrecognized arguments (T-6027)
TITLE: Task ac edit takes the new text after N (T-6027)
LESSON: A verb that takes text must accept it the way its sibling verbs do: a positional as well as the flag.
NUMBERS: none: an argument-shape fix, no metric moved
DOCS: docs/map/guide-1.md (the ac edit usage in R1-R4)
LENSES: cost: argparse gains one optional positional, no extra calls, times ~100 agents; error: bad input is refused with UsageError before any write, fails closed; races: none new, the write still goes through `mutate()`; test: `AcEdit.test_positional_text_after_the_number_edits_the_text_and_keeps_the_verify` fails without the change ("unrecognized arguments"); input: argv words from the shell become criterion text, quoted or not.
## Measurements
none: an argument-shape fix, no metric moved
## Lessons
- A verb that takes text must accept it the way its sibling verbs do: a positional as well as the flag.
## Plan gaps
- failed first: step 1 test-first: positional text, positional 'text :: cmd', the old --text form; find the module that te…
- failed first: step 2 parse edit's positional text in cli.py's task ac handler
## Files touched
- plugin/tests/test_cli.py
- plugin/lib/sampo/cli.py
- docs/map/guide-1.md
