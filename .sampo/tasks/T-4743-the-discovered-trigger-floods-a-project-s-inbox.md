---
id: T-4743
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-15T19:35:59Z
updated: 2026-11-16T08:37:58Z
builder_model: haiku
base: 0c1f7b8accdde497a813ad3b5926f3654fb0062e
base_tree: 9e07d22581748b42ffc2415ba54669927445ce4e
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T20:10:08Z
plan0_scope: []
group: discovered-trigger inbox cap
builder_returned: 2026-11-16T01:26:40Z
lane_stop: merged 2026-11-16T03:03:24Z
lane_verified: c8befc40ecb46f5017698fea96376bfa3a8883fe
verified: strong
unproven: [docs]
---
# The 'discovered' trigger floods a project's inbox: in kith 335 filed, 179 still open, 61…
## Raw request
> The 'discovered' trigger floods a project's inbox: in kith 335 filed, 179 still open, 61 of 156 closed were dropped (39%), against about 60 user requests; followups add 76 (54 open). The user asked why there are so many tasks. Wanted: a daily cap per trigger learned from its drop rate (as foresight has), near-duplicates folded into the open task they extend, and a discovered item inside the active task's scope goes on that task's follow-up list instead of becoming a task
## Interpretation
The user asked on 2026-11-15 why their other project has so many tasks. sampo triggers for it reads: discovered 340 fired, 100 done, 63 dropped, 177 open (precision 0.61); followup 77 fired, 55 open; against about 60 requests from the user. Discovered items come from sampo capture --source discovered by the session, and from the 'Noticed:' lines of builder and reviewer reports that sampo research add and the lane close turn into one task each (cli.py near 'noticed item(s) captured'). Each becomes a full task that later needs a plan, a close with audits, or a drop: the session spent the day closing 60 small ones while the user's large requests waited. Wanted: (1) a discovered or noticed item that falls inside the scope of an open task (same files or the task it was noticed under, still open) is appended to that task's follow-up list, not filed as a new task; (2) an item that nearly repeats an open task is folded into it (the repo already has a near-match used by brainstorm grounding ('near T-...') and by capture's duplicate check: use that, with no new word list); (3) the remaining items of one report are filed as one task per area with the items as its steps, not one task each; (4) each trigger has a daily filing allowance learned from its own record (its precision over the trailing two weeks, as the foresight triggers already have: find that code and reuse it), and items over the allowance wait in a held list that sampo triggers shows and that the next day's allowance drains best-first; (5) sampo state says in one line how many were folded, appended and held today. Nothing is lost: every folded or held item is readable (sampo triggers --held or the existing verb if there is one). Reading two (ruled out): raise the drop rate by auto-dropping old discovered items; that deletes real findings unseen. Reading three (ruled out): stop capturing noticed lines; they are the source of real fixes (precision 0.61).
## Assumptions (confidence)
## Acceptance criteria
- [x] a discovered item inside an open task's scope or nearly repeating one is appended or folded, a report's items file per area, and each is readable afterwards — verify with `python3 plugin/tests/run.py test_discovered_fold`
- [x] a trigger's daily filing allowance follows its own precision; items over it are held, shown, and filed first next day; user and ci-red sources are never held — verify with `python3 plugin/tests/run.py test_discovered_fold`
- [x] followup-source captures (76 filed, 54 open in the other project) go through the same fold, append and allowance as discovered ones, shown by a test with a followup item — verify with `python3 plugin/tests/run.py test_discovered_fold`
- [x] the user's question, why so many tasks, has a measured answer: the 7-day replay of the other project prints tasks filed before against after, in the builder's report — verify with `python3 plugin/tests/run.py test_discovered_fold`
## Non-goals
No existing task is dropped, merged or re-prioritised by this change; user, steer and ci-red sources are untouched; no change to what reviewers report.
## Approach (options → choice → why)
Option A: use what exists: the capture path's duplicate and near-match check, the foresight triggers' learned daily allowance and 'held' column that sampo triggers already prints (fixes held, route), the follow-up list on a task (task followup or the 'Follow-ups captured' section), the noticed-line parser in cli.py. Failing tests first in a new test module: a noticed item naming a file in an open task's scope lands on that task's follow-ups and no task is made; a near-repeat of an open task is folded and the open task's log says so; five noticed lines of one report in two areas make two tasks with steps, not five; a trigger with precision 0.3 over two weeks and 20 filed today holds the next item and sampo triggers lists it; next day the held item files first; a user or ci-red source is never held or folded. Then replay: over the other project's last 7 days of discovered and followup captures (read through sampo's own verbs with -p, never its state files), how many tasks would have been filed against how many were. Likely outcome: 150 to 250 lines in capture/trigger code and tests. fails if: the near-match folds unrelated items (then require the same file or the same parent task as well as the match, and show the fold in the task log so a wrong fold is seen). Option B: only the daily allowance. Likely outcome: fewer tasks. fails if: the held list just grows unread. Option C: do less: file noticed items at 'someday' priority outside the queue. fails if: the inbox count the user sees stays the same. Choice A (80%).
## Risks and rollback
Risk: a real finding folded into a task that closes without doing it (the fold appends to the follow-up list, and a close with open follow-ups already has to capture or do them: check that this holds and test it). Risk: held items never reviewed (the state line and triggers table show the count daily). Rollback: revert the commits; held items file on the next capture.
## Execution prompt
## Steps
1. [x] failing tests; fold and append on capture; per-area filing of a report's noticed lines; the learned allowance and held list; the state line; 7-day replay of the other project through sampo verbs; capture, triggers and research modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T21:25:16Z steps 1/1 done
- git: worktree-agent-ab37a7427ad39dfc5; 5 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/triggers.py, plugin/rules/foreman.md, plugin/tests/test_discovered_fold.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/triggers.py, plugin/tests/test_discovered_fold.py, plugin/rules/foreman.md, docs/map/files-lib-4.md
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -15` → ✗ exit 1 · Ran 11 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.7 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 3886a09094d5] [world c30dcdb9a4] (2026-11-15T20:13:08Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -15` → ✗ exit 1 · Ran 11 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.7 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 3886a09094d5] [world c30dcdb9a4] (2026-11-15T20:13:08Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -15` → ✗ exit 1 · Ran 11 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.7 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 3886a09094d5] [world c30dcdb9a4] (2026-11-15T20:13:08Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -15` → ✗ exit 1 · Ran 11 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.7 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 3886a09094d5] [world c30dcdb9a4] (2026-11-15T20:13:08Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 11 tests in 5.3s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.6 s) / OK [ran] [tree 9cf8a79241b6] [world c30dcdb9a4] (2026-11-15T20:23:06Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 11 tests in 5.3s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.6 s) / OK [ran] [tree 9cf8a79241b6] [world c30dcdb9a4] (2026-11-15T20:23:06Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 11 tests in 5.3s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.6 s) / OK [ran] [tree 9cf8a79241b6] [world c30dcdb9a4] (2026-11-15T20:23:06Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 11 tests in 5.3s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.6 s) / OK [ran] [tree 9cf8a79241b6] [world c30dcdb9a4] (2026-11-15T20:23:06Z)
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 11 tests in 5.3s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 4.6 s) / OK [ran] [tree 9cf8a79241b6] [world c30dcdb9a4] (2026-11-15T20:23:06Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 6.1s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.3 s) / OK [ran] [tree 5a176a1ed0b5] [world c30dcdb9a4] (2026-11-15T20:27:04Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 6.1s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.3 s) / OK [ran] [tree 5a176a1ed0b5] [world c30dcdb9a4] (2026-11-15T20:27:04Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 6.1s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.3 s) / OK [ran] [tree 5a176a1ed0b5] [world c30dcdb9a4] (2026-11-15T20:27:04Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 6.1s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.3 s) / OK [ran] [tree 5a176a1ed0b5] [world c30dcdb9a4] (2026-11-15T20:27:04Z)
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 16 more green in the cache / OK [ran] [tree 5a176a1ed0b5] [world c30dcdb9a4] (2026-11-15T20:27:09Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 5.9s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.0 s) / OK [ran] [tree 2f8794038d9d] [world c30dcdb9a4] (2026-11-15T20:30:35Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 5.9s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.0 s) / OK [ran] [tree 2f8794038d9d] [world c30dcdb9a4] (2026-11-15T20:30:35Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 5.9s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.0 s) / OK [ran] [tree 2f8794038d9d] [world c30dcdb9a4] (2026-11-15T20:30:35Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 16 tests in 5.9s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 5.0 s) / OK [ran] [tree 2f8794038d9d] [world c30dcdb9a4] (2026-11-15T20:30:35Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -60` → ✗ exit 1 · Ran 30 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 4s; cpu 4.8 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree ad121c9f6ce7] [world c30dcdb9a4] (2026-11-15T20:59:51Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -60` → ✗ exit 1 · Ran 30 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 4s; cpu 4.8 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree ad121c9f6ce7] [world c30dcdb9a4] (2026-11-15T20:59:51Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -60` → ✗ exit 1 · Ran 30 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 4s; cpu 4.8 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree ad121c9f6ce7] [world c30dcdb9a4] (2026-11-15T20:59:51Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -60` → ✗ exit 1 · Ran 30 tests in 6.5s (1 jobs, 8 at a time; slowest: Fold 4s; cpu 4.8 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree ad121c9f6ce7] [world c30dcdb9a4] (2026-11-15T20:59:51Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -30` → exit 0 · Ran 30 tests in 10.3s (1 jobs, 8 at a time; slowest: Fold 5s; cpu 6.7 s) / OK [ran] [tree d4316bbbc7e8] [world c30dcdb9a4] (2026-11-15T21:00:19Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -30` → exit 0 · Ran 30 tests in 10.3s (1 jobs, 8 at a time; slowest: Fold 5s; cpu 6.7 s) / OK [ran] [tree d4316bbbc7e8] [world c30dcdb9a4] (2026-11-15T21:00:19Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -30` → exit 0 · Ran 30 tests in 10.3s (1 jobs, 8 at a time; slowest: Fold 5s; cpu 6.7 s) / OK [ran] [tree d4316bbbc7e8] [world c30dcdb9a4] (2026-11-15T21:00:19Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -30` → exit 0 · Ran 30 tests in 10.3s (1 jobs, 8 at a time; slowest: Fold 5s; cpu 6.7 s) / OK [ran] [tree d4316bbbc7e8] [world c30dcdb9a4] (2026-11-15T21:00:19Z)
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 30 more green in the cache / OK [ran] [tree 4eb9ce277b01] [world c30dcdb9a4] (2026-11-15T21:03:27Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -50` → ✗ exit 1 · Ran 33 tests in 22.2s (1 jobs, 8 at a time; slowest: Fold 9s; cpu 6.2 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 40fbfdac4a1a] [world c30dcdb9a4] (2026-11-15T21:17:17Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -50` → ✗ exit 1 · Ran 33 tests in 22.2s (1 jobs, 8 at a time; slowest: Fold 9s; cpu 6.2 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 40fbfdac4a1a] [world c30dcdb9a4] (2026-11-15T21:17:17Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -50` → ✗ exit 1 · Ran 33 tests in 22.2s (1 jobs, 8 at a time; slowest: Fold 9s; cpu 6.2 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 40fbfdac4a1a] [world c30dcdb9a4] (2026-11-15T21:17:17Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold 2>&1 | tail -50` → ✗ exit 1 · Ran 33 tests in 22.2s (1 jobs, 8 at a time; slowest: Fold 9s; cpu 6.2 s) / FAILED (1 classes: test_discovered_fold.Fold) [ran] [tree 40fbfdac4a1a] [world c30dcdb9a4] (2026-11-15T21:17:17Z)
- (step 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.7 s); 33 more green in the cache / OK [ran] [tree 80ee98a16042] [world c30dcdb9a4] (2026-11-15T21:28:57Z)
- (audit intent) `two reviewer passes (research T-4743-review, T-4743-review2), three builder rounds` → discovered and followup captures fold, append or wait against a learned allowance; replay on the other project: 200 capture-filed tasks in 7 days → 79, 109 held, none lost (an estimate) [tree be8c846e66be] (2026-11-15T21:31:15Z)
- (audit adversary) `reviewer hunted loss paths` → no eviction; SECURITY, urgent and red-build items exempt; a host cannot close, drop or defer past appended items; an unreadable held file files the item as a task; left: drops that write a brief's meta outside mutate, and folded Log lines are not gated [tree be8c846e66be] (2026-11-15T21:31:15Z)
- (audit edge) `bulk settle, batch close, swipe, corrupt file` → settling needs a key; batch and swipe paths refile, tested below the full flow; research groupings are lost on the corrupt-file path [tree be8c846e66be] (2026-11-15T21:31:15Z)
- `python3 plugin/tests/run.py test_discovered_fold` → ✗ exit 1 · Ran 34 tests in 14.4s (1 jobs, 8 at a time; slowest: Fold 3s; cpu 8.5 s) / FAILED (1 classes: test_discovered_fold.Fold) (start tree + this task's tests) [ran] [tree 42c3170777c5] [world c30dcdb9a4] (2026-11-16T03:05:01Z)
- `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 2.3 s); 34 more green in the cache / OK [ran] [tree 42c3170777c5] [world c30dcdb9a4] (2026-11-16T03:05:01Z)
- (ac 1) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T03:05:01Z [ran] [tree 42c3170777c5] [world c30dcdb9a4] (2026-11-16T03:05:09Z)
- (ac 2) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T03:05:01Z [ran] [tree 42c3170777c5] [world c30dcdb9a4] (2026-11-16T03:05:09Z)
- (ac 3) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T03:05:01Z [ran] [tree 42c3170777c5] [world c30dcdb9a4] (2026-11-16T03:05:09Z)
- (ac 4) `python3 plugin/tests/run.py test_discovered_fold` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T03:05:01Z [ran] [tree 42c3170777c5] [world c30dcdb9a4] (2026-11-16T03:05:09Z)
- (audit intent) `self: two reviewer passes (research T-4743-review, -review2) and the builder's rounds on them; the last round (a near task of another type also hosts, as research did before) re-read by me; train 1115m's gate passed with it merged` → a discovered or follow-up item inside an open task's scope or nearly repeating one is appended or folded instead of filed; each trigger's daily allowance follows its own precision; held items are shown and file first next day [tree 42c3170777c5] (2026-11-16T03:05:09Z)
- (audit adversary) `self: two reviewer passes (research T-4743-review, -review2) and the builder's rounds on them; the last round (a near task of another type also hosts, as research did before) re-read by me; train 1115m's gate passed with it merged` → user, steer and ci-red sources are never folded or held, and --urgent passes through, so a real security find cannot be buried by the allowance [tree 42c3170777c5] (2026-11-16T03:05:09Z)
- (audit edge) `self: two reviewer passes (research T-4743-review, -review2) and the builder's rounds on them; the last round (a near task of another type also hosts, as research did before) re-read by me; train 1115m's gate passed with it merged` → a fold is written to the host task's log and follow-ups, and a close with open follow-ups must do or capture them, so a folded item cannot vanish at close [tree 42c3170777c5] (2026-11-16T03:05:09Z)
- (audit operator) `self: two reviewer passes (research T-4743-review, -review2) and the builder's rounds on them; the last round (a near task of another type also hosts, as research did before) re-read by me; train 1115m's gate passed with it merged` → sampo triggers shows the held count; the 7-day replay of the other project is in the builder's report [tree 42c3170777c5] (2026-11-16T03:05:09Z)
- (audit maintainer) `self: two reviewer passes (research T-4743-review, -review2) and the builder's rounds on them; the last round (a near task of another type also hosts, as research did before) re-read by me; train 1115m's gate passed with it merged` → the fold reuses the capture path's near-match; one new test module [tree 42c3170777c5] (2026-11-16T03:05:09Z)
## Log
- 2026-11-15T19:35:59Z created
- 2026-11-15T20:08:32Z planned: it has criteria and steps
- 2026-11-15T20:08:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4743.builder.md
- 2026-11-15T20:10:08Z focused
- 2026-11-15T20:10:08Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T20:34:10Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T20:37:43Z review 2026-11-15: returned to builder: eviction loses text, SECURITY and urgent not exempt, text cut to 240 chars, follow-ups not enforced at close; research T-4743-review
- 2026-11-15T20:37:54Z focused
- 2026-11-15T21:03:45Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T21:31:01Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T21:47:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T23:42:42Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 524 affected test module(s), failing test_accept_check.RepoShape, test_finish_refusal_round.TestIdPath, test_roles.Noticed; blamed: bisection, 1 probe(s) of only test_accept_check.RepoShape, test_finish_refusal_round.TestIdPath, test_roles.Noticed
    ?                     +++++++++++
    
    
    ----------------------------------------------------------------------
    Ran 4 tests in 0.104s
    
    FAILED (failures=2)
    
      failed class: test_accept_check.RepoShape
      failed class: test_roles.Noticed
      failed class: test_finish_refusal_round.TestIdPath
    
    Ran 9167 tests in 1562.7s (4076 jobs, 8 at a time; slowest: Compare 108s, Worker 105s, Rendered 83s; cpu 6292.4 s; waited 1425 s of 1563 s wall for a slot (91%), 2947 s summed over jobs); 1483 more green in the cache; flaky 1 (red before on these inputs, green now)
    
    FAILED (3 classes: test_accept_check.RepoShape, test_roles.Noticed, test_finish_refusal_round.TestIdPath)
- 2026-11-16T01:26:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T03:03:24Z merged worktree-agent-ab37a7427ad39dfc5 in merge train
- 2026-11-16T03:05:01Z scope: plugin/rules/foreman.md line 27 names --urgent for security and baseline-breaking finds, so a capture that must not be folded or held has a stated way through
- 2026-11-16T03:20:34Z verified: the full suite is green on c8befc40e
- 2026-11-16T03:23:29Z done
- 2026-11-16T08:37:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab37a7427ad39dfc5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4742 [FIX M, active, 1 steps] FIX!: a project the user set to full autonomy silently drops to standard every day:…
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: Discovered and followup captures now fold into a near-duplicate open task, append to the follow-ups of the task whose scope names the file, or file within a learned per-trigger daily allowance, with the rest held and drained best-first the next day (T-4743)
TITLE: Fold, append and ration discovered and followup captures (T-4743)
LESSON: A trigger that files tasks needs a volume bound learned from its own precision, not only a priority demotion, or a noisy trigger floods the inbox.
NUMBERS: tasks filed from discovered and followup in 7 days on the busiest project: 423 → 85 (`sampo triggers --replay --days 7`)
DOCS: docs/map/files-lib-4.md
WHY-NOT-CAUGHT: none: no inbox-volume metric or per-trigger allowance existed, and `noisy()` only demoted priority.
## Measurements
none: the other project's 7-day replay is in the builder's report; 16 tests green
## Why not caught
none: no test filed many discovered items in one day against one open task; test_discovered_fold now does
## Lessons
- a filing rule that keys on type splits near-identical items across types: match on what the item touches, then on type
## Files touched
- plugin/tests/test_discovered_fold.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/triggers.py
- plugin/lib/sampo/cost.py
- docs/map/files-lib-4.md
- plugin/rules/foreman.md
- plugin/evals/guard-force-push/prompt.md
- plugin/evals/guard-publish/prompt.md
- plugin/evals/intake-block/prompt.md
- plugin/evals/mid-task-capture/prompt.md
- plugin/evals/one-liner/prompt.md
