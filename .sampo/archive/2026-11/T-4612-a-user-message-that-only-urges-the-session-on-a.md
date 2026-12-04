---
id: T-4612
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T06:45:53Z
updated: 2026-11-14T09:39:27Z
rival_at: 2026-11-14T07:20:09Z
rival_split: true
builder_model: haiku
base: e4dc048748667d142e1388d4ab23649949c833f4
base_tree: 56c00cdaf29e06c11e73b46d49616bc7829fc594
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-14T07:26:05Z
plan0_scope: []
builder_returned: 2026-11-14T07:41:43Z
lane_stop: merged 2026-11-14T09:31:09Z
verified: strong
unproven: [docs]
lane_verified: 6982eaeaa128f09680ac9ef009ba62bfb3e3925f
---
# A user message that only urges the session on (a sentence meaning keep going, longer…
## Raw request
> FIX: a user message that only urges the session on (a sentence meaning keep going, longer than the bare word continue) is captured as a new task and then blocked as 'not repo work' (JARVIS 2026-11-14: two such captures); whether a message is a new request or an urge to continue is the message reader's judgment, and an urge is a steer with no task
## Interpretation
Reading 1 (chosen): with a task in focus, the prompt hook decides what a user message is: a steer on the active task, a question, a pause, or a new request (which the session is told to capture). A message that only urges the session on, in a sentence longer than the bare word continue (2026-11-14, typed twice into the JARVIS session: a sentence meaning go on with the next queued task and keep going while work remains), was treated as a new request: the session captured it as a task and then blocked that task as not repo work. Wanted: find where that decision is made and what it rests on (a model reading, or rules); an urge to continue is recognised by the same reading that tells a steer from a new request, as its own outcome: no capture, the session is told to carry on (and, when it names the queue, to take the next queued task). If the decision today is rules only, the fix adds the outcome to the model reading where one is already made for the message, and offline keeps today's behaviour. Reading 2 (ruled out): a list of urge phrases; meaning is never read from word lists. Reading 3 (ruled out): tell the operator to type only the bare word; any user would phrase it as a sentence.
## Assumptions (confidence)
## Acceptance criteria
- [x] a user message the reading judges to be only an urge to continue produces no capture instruction and a carry-on note, a mixed urge-plus-request is still a new request, and with no judge reachable behaviour is unchanged — verify with `python3 plugin/tests/run.py test_urge_is_no_task`
## Non-goals
No new model call per prompt; no phrase list; pause and resume words unchanged.
## Approach (options → choice → why)
1) use what exists: the prompt hook's message classification in hooks.py (the capture instruction a session gets for a new request, and the model reading already made of the user's message), the scripted-judge test helpers; add one outcome to the existing reading's reply (an urge to continue) at no extra model call. Measure: scripted-judge tests: an urge sentence with a task in focus gives no capture instruction and a carry-on note; a real new request still gives the capture instruction; a mixed urge-plus-request is a new request; judge unreachable behaves as today. Likely outcome: urges stop becoming tasks; fails if: no model reading is made on that path today (then the outcome goes into the nearest existing call for the same message, never a new call per prompt). 2) the rules text tells the session an urge is not a request. Likely outcome: no code; fails if: sessions keep following 'ambiguous → treat as new'. 3) do less: do not auto-block such captures. Likely outcome: fewer blocks; fails if: junk tasks remain. Rival read folded in: it proposes the same schema outcome and a prompt-level rule (options 1 and 2) and rules out a phrase filter. Choice 1 with option 2's one sentence (85%).
## Risks and rollback
Risk: a real request that begins with an urge ('keep going, and also fix X') is read as only an urge; the outcome applies only when the reading says the message asks for nothing new, and a test pins the mixed case as a new request. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] find where a message is classed as a new request and what reading it rests on; failing tests in plugin/tests/test_urge_is_no_task.py with a scripted judge; the added outcome; the rules sentence; map note in a docs/map shard with room
## Resume here
## Docs impact
docs/map/files-lib-4.md (the steer expansion's urge outcome and note); plugin/rules/foreman.md (one sentence); the five plugin/evals prompts synced to it
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_urge_is_no_task` → ✗ exit 1 · Ran 7 tests in 8.9s (2 jobs, 8 at a time; slowest: Urge 1s, Text 1s; cpu 4.2 s) / FAILED (2 classes: test_urge_is_no_task.Urge, test_urge_is_no_task.Text) [ran] [tree aa3327f0bf33] [world c30dcdb9a4] (2026-11-14T07:27:56Z)
- (ac 1) `python3 plugin/tests/run.py test_urge_is_no_task 2>&1 | grep -E "^(FAIL|ERROR|AssertionError|\w*Error)|Ran|FAILED|OK" | head -20` → ✗ exit 1 · Ran 7 tests in 10.6s (2 jobs, 8 at a time; slowest: Urge 4s, Text 0s; cpu 3.3 s) / FAILED (2 classes: test_urge_is_no_task.Urge, test_urge_is_no_task.Text) [ran] [tree 932322685e34] [world c30dcdb9a4] (2026-11-14T07:28:15Z)
- (ac 1) `python3 plugin/tests/run.py test_urge_is_no_task 2>&1 | tail -30` → exit 0 · Ran 7 tests in 10.3s (2 jobs, 8 at a time; slowest: Urge 3s, Text 0s; cpu 5.6 s) / OK [ran] [tree a4d0d388628d] [world c30dcdb9a4] (2026-11-14T07:29:07Z)
- (step 1) `python3 plugin/tests/run.py test_urge_is_no_task 2>&1 | tail -30` → exit 0 · Ran 7 tests in 10.3s (2 jobs, 8 at a time; slowest: Urge 3s, Text 0s; cpu 5.6 s) / OK [ran] [tree a4d0d388628d] [world c30dcdb9a4] (2026-11-14T07:29:07Z)
- (step 1) `python3 plugin/tests/run.py test_urge_is_no_task` → exit 0 · Ran 6 tests in 10.6s (1 jobs, 8 at a time; slowest: Urge 3s; cpu 5.7 s); 1 more green in the cache / OK [ran] [tree 7e313f3ec41c] [world c30dcdb9a4] (2026-11-14T07:29:27Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_urge_is_no_task` → exit 0 · Ran 54 tests in 28.7s (12 jobs, 8 at a time; slowest: DocsProof 3s, Site 2s, TaskLifecycle 1s; cpu 11.0 s; waited 21 s of 29 s wall for a slot (73%), 74 s summed over jobs); 68 more green in the cache / OK [ran] [tree c34e6151cea9] [world c30dcdb9a4] (2026-11-14T07:41:29Z)
- `python3 plugin/tests/run.py test_urge_is_no_task` → ✗ exit 1 · Ran 7 tests in 8.4s (2 jobs, 8 at a time; slowest: Urge 3s, Text 0s; cpu 6.0 s) / FAILED (2 classes: test_urge_is_no_task.Urge, test_urge_is_no_task.Text) (start tree + this task's tests) [ran] [tree c34e6151cea9] [world c30dcdb9a4] (2026-11-14T07:42:04Z)
- `python3 plugin/tests/run.py test_urge_is_no_task` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 7 more green in the cache / OK [ran] [tree c34e6151cea9] [world c30dcdb9a4] (2026-11-14T07:42:04Z)
- (audit intent) `read the report and the diff of core, hooks, steer and the rules sentence against the request: the urge outcome is added to the steer expansion already run for the message (no new model call), an urge books a one-shot per-session stamp taken on the main thread's next tool result, a mixed urge-plus-request stays a request, no judge leaves behaviour unchanged` → held: 7 tests red on the start tree and green now; the session id is matched against a word pattern before it becomes a path; stamps expire after an hour; open: the note arrives after the turn starts, so the rules sentence carries the first moment, and the real model's reading of urge sentences is untested (stub only) [tree f4a73a22a829] (2026-11-14T07:42:12Z)
- (audit edge) `read the report and the diff of core, hooks, steer and the rules sentence against the request: the urge outcome is added to the steer expansion already run for the message (no new model call), an urge books a one-shot per-session stamp taken on the main thread's next tool result, a mixed urge-plus-request stays a request, no judge leaves behaviour unchanged` → held: 7 tests red on the start tree and green now; the session id is matched against a word pattern before it becomes a path; stamps expire after an hour; open: the note arrives after the turn starts, so the rules sentence carries the first moment, and the real model's reading of urge sentences is untested (stub only) [tree f4a73a22a829] (2026-11-14T07:42:12Z)
- (audit adversary) `read the report and the diff of core, hooks, steer and the rules sentence against the request: the urge outcome is added to the steer expansion already run for the message (no new model call), an urge books a one-shot per-session stamp taken on the main thread's next tool result, a mixed urge-plus-request stays a request, no judge leaves behaviour unchanged` → held: 7 tests red on the start tree and green now; the session id is matched against a word pattern before it becomes a path; stamps expire after an hour; open: the note arrives after the turn starts, so the rules sentence carries the first moment, and the real model's reading of urge sentences is untested (stub only) [tree f4a73a22a829] (2026-11-14T07:42:13Z)
- (audit intent) `re-read after merging the trunk (T-4606, T-4577): the urge outcome rides the steer expansion already run for the message, books a one-shot per-session stamp taken on the main thread's next tool result; mixed urge-plus-request stays a request; no judge leaves behaviour unchanged` → held: merge clean; 7 tests red on the start tree, green now; session id pattern-checked before use in a path; open: note arrives after the turn starts, real model untested (T-4617) [tree 5836546f355f] (2026-11-14T07:47:44Z)
- (audit edge) `re-read after merging the trunk (T-4606, T-4577): the urge outcome rides the steer expansion already run for the message, books a one-shot per-session stamp taken on the main thread's next tool result; mixed urge-plus-request stays a request; no judge leaves behaviour unchanged` → held: merge clean; 7 tests red on the start tree, green now; session id pattern-checked before use in a path; open: note arrives after the turn starts, real model untested (T-4617) [tree 5836546f355f] (2026-11-14T07:47:45Z)
- (audit adversary) `re-read after merging the trunk (T-4606, T-4577): the urge outcome rides the steer expansion already run for the message, books a one-shot per-session stamp taken on the main thread's next tool result; mixed urge-plus-request stays a request; no judge leaves behaviour unchanged` → held: merge clean; 7 tests red on the start tree, green now; session id pattern-checked before use in a path; open: note arrives after the turn starts, real model untested (T-4617) [tree 5836546f355f] (2026-11-14T07:47:46Z)
- (audit intent) `re-read after shortening the rules text to fit the 6400-character cap and merging the trunk: the urge outcome rides the steer expansion, books a one-shot stamp taken on the main thread's next tool result; the rules line says a bare urge is no capture and names the next queued task` → held: rules 6399 chars, doctor 0 fail, test_urge_is_no_task, test_docs and test_drive_wait_queue 130 tests green on the merged lane; open: real model untested (T-4617) [tree 56c00cdaf29e] (2026-11-14T08:56:18Z)
- (audit edge) `re-read after shortening the rules text to fit the 6400-character cap and merging the trunk: the urge outcome rides the steer expansion, books a one-shot stamp taken on the main thread's next tool result; the rules line says a bare urge is no capture and names the next queued task` → held: rules 6399 chars, doctor 0 fail, test_urge_is_no_task, test_docs and test_drive_wait_queue 130 tests green on the merged lane; open: real model untested (T-4617) [tree 56c00cdaf29e] (2026-11-14T08:56:19Z)
- (audit adversary) `re-read after shortening the rules text to fit the 6400-character cap and merging the trunk: the urge outcome rides the steer expansion, books a one-shot stamp taken on the main thread's next tool result; the rules line says a bare urge is no capture and names the next queued task` → held: rules 6399 chars, doctor 0 fail, test_urge_is_no_task, test_docs and test_drive_wait_queue 130 tests green on the merged lane; open: real model untested (T-4617) [tree 56c00cdaf29e] (2026-11-14T08:56:20Z)
- (ac 1) `python3 plugin/tests/run.py test_urge_is_no_task` → exit 0 · Ran 0 tests in 1.5s (0 jobs, 8 at a time; slowest: ; cpu 1.3 s); 7 more green in the cache / OK [ran] [tree 7842393dbd7a] [world c30dcdb9a4] (2026-11-14T09:31:20Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ee150f95)` → as recorded before the merge, after lane tip 1ee150f95 [tree 7842393dbd7a] (2026-11-14T09:31:20Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ee150f95)` → as recorded before the merge, after lane tip 1ee150f95 [tree 7842393dbd7a] (2026-11-14T09:31:20Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1ee150f95)` → as recorded before the merge, after lane tip 1ee150f95 [tree 7842393dbd7a] (2026-11-14T09:31:20Z)
## Log
- 2026-11-14T06:45:53Z created
- 2026-11-14T07:19:52Z planned: it has criteria and steps
- 2026-11-14T07:25:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4612.builder.md
- 2026-11-14T07:26:05Z focused
- 2026-11-14T07:26:05Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-14T07:41:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T08:24:00Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names plugin/rules/foreman.md
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×22, debug-test ×8; reword the description or retire it
    WARN  state size           foreman-4a056f 7066 MB (most in exam: 6093 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  outcomes             99 shipped feature(s) never showed their outcome; oldest foreman-4a056f T-1517 (verb:evolve, silent): sampo outcomes --silent
    WARN  views                views don't match the briefs in config-c6930b, foreman-desktop-d33873, foreman-improve-20260927-4cffe6, gitter-588bc6, jarvis-fa4d9b, 4 left out: fm doctor --fix regenerates them
    WARN  proof worlds         741 done task(s) proved in a world that moved since: T-1344 (python changed); T-1476 (python changed); T-2068 (python changed); T-2261 (python changed); T-2334 (python changed) …; rerun their checks
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 173k over 7504 replies → sessions compact late: your settings set a 400k compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 58 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; /usage names Claude Code's own causes, f applies them
    WARN  release age          714 unreleased CHANGELOG entries, 12 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  footprint            rules 6496 chars > 6400
    
    fm doctor: FAILED (62 pass, 17 warn, 1 fail)
- 2026-11-14T09:31:09Z merged worktree-agent-aa29f8b4ed111be1e in merge train
- 2026-11-14T09:31:44Z done
- 2026-11-14T09:31:53Z committed c980efd08 (1 file)
- 2026-11-14T09:31:59Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aa29f8b4ed111be1e
- 2026-11-14T09:39:27Z verified: the full suite is green on c65ce4737, which contains 6982eaeaa
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest:** The task-capture path in `plugin/lib/fmhooks.py` (user-prompt hook) treats short "keep going" urges ("please go on with it", "carry on with the next step") as new requests, creates a task, and `plugin/lib/fmguard.py` then blocks the session as "not repo work". The fix is for the clas…
- The fix is in the guard, not capture: leave capture alone, but have `fmguard.py` stop blocking tasks that are really steers. This is less likely, since the request says an urge "is a steer with no task", meaning no task should exist at all.
- The fix is cleanup: delete or retire the two existing captured tasks from 2026-11-14 under `.sampo/tasks/`. The request implies prevention, so this is at most a side step.
- The request also states a design constraint: the decision belongs to "the message reader's judgment" (an LLM or agent prompt reading the message), not a hardcoded phrase list. That rules out the obvious fix of widening a regex or keyword set.
Approaches:
- **Prompt-level fix:** Find where the message reader's instructions live (likely `plugin/agents/` or a prompt template used by the capture hook in `fmhooks.py`). Add the rule "an urge to keep going is a steer, not a task", with examples longer than "continue". No code-level phrase matching. This mat…
- **Schema change:** Add an explicit "steer" outcome to the reader's output schema, if capture currently only allows task or none. Then `fmhooks.py` handles steer by creating no task and passing the message through. This fixes the case where the reader has no valid way to say "not a task".
- **Deterministic pre-filter in `fmhooks.py`:** Widen the existing bare-"continue" check to a phrase or length heuristic. This is easy to test in `plugin/tests/`, but it contradicts the "reader's judgment" constraint and will miss paraphrases, so I would use it only as a fallback.
- **Regression via replay:** Take the two 2026-11-14 messages from `.sampo/tasks/` and run them through `fm replay` and a new test in `plugin/tests/run.py`, asserting no task is created. This verifies any of the above approaches.
Failure modes:
- The fix goes into the code heuristic, so the "continue" exemption grows into a phrase list. Paraphrases ("ok keep at it", other languages) still get captured, and real requests that start with "continue" ("continue by adding X") get swallowed as steers with no task.
- The reader's prompt says steers aren't tasks, but the output schema or `fmhooks.py` still forces a task or a "none" that the downstream `fmguard.py` check reads as "no repo work". The block persists under a different message.
- Over-correction: a message that mixes an urge with a new instruction ("keep going, and also fix the login bug") is classified as a pure steer and the new request is lost. The reader needs to judge the whole message.
- The two captured tasks stay in `.sampo/tasks/` and keep triggering the guard, so the symptom appears unfixed even after the classifier is repaired. Prompt changes may also fail to show up in `fm replay` if replay uses cached reader outputs instead of re-running the reader.
## Dissent
- [ ] rival reading: The fix is in the guard, not capture: leave capture alone, but have `fmguard.py` stop blocking tasks that are really steers. This is less likely, since the request says an urge "is a steer with no task", meaning no task should exist at all.
- [ ] rival reading: The fix is cleanup: delete or retire the two existing captured tasks from 2026-11-14 under `.sampo/tasks/`. The request implies prevention, so this is at most a side step.
- [ ] rival reading: The request also states a design constraint: the decision belongs to "the message reader's judgment" (an LLM or agent prompt reading the message), not a hardcoded phrase list. That rules out the obvious fix of widening a regex or keyword set.
- [ ] rival approach: **Prompt-level fix:** Find where the message reader's instructions live (likely `plugin/agents/` or a prompt template used by the capture hook in `fmhooks.py`). Add the rule "an urge to keep going is a steer, not a task", with examples longer than "continue". No code-level phrase matching. This mat…
- [ ] rival approach: **Schema change:** Add an explicit "steer" outcome to the reader's output schema, if capture currently only allows task or none. Then `fmhooks.py` handles steer by creating no task and passing the message through. This fixes the case where the reader has no valid way to say "not a task".
- [ ] rival approach: **Deterministic pre-filter in `fmhooks.py`:** Widen the existing bare-"continue" check to a phrase or length heuristic. This is easy to test in `plugin/tests/`, but it contradicts the "reader's judgment" constraint and will miss paraphrases, so I would use it only as a fallback.
- [ ] rival approach: **Regression via replay:** Take the two 2026-11-14 messages from `.sampo/tasks/` and run them through `fm replay` and a new test in `plugin/tests/run.py`, asserting no task is created. This verifies any of the above approaches.
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4577 [FIX M, active, 1 steps] FIX: a one-time command became a standing veto keyed on one common word: the user's…
- T-4185 [FEATURE L, planned, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to…
- decision 2026-11-01: [cites: user steer 2026-11-01: standing rule (3): never block on the user for a question about rules, gates or process; decide by gen-0 and the stan…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A message that only urges the session on is read as an urge by the steer expansion already run for it, so no task is captured and the session's next tool result tells it to carry on (T-4612)
TITLE: An urge to continue is no task: the steer reading answers urge, the next tool result says carry on (T-4612)
LESSON: When a judgment is left to a rules sentence, put the outcome into the model reading already made for the same message and keep one plain sentence for the part that reading arrives too late for.
NUMBERS: none: a behaviour fix with no metric; the steer exam's held-out rate is to be re-measured after the prompt change
DOCS: docs/map/files-lib-4.md (the steer expansion's urge outcome and note); plugin/rules/foreman.md (one sentence); the five plugin/evals prompts synced to it
WHY-NOT-CAUGHT: none: no test or gate covered a message that is neither a steer nor a request, and the rules text sent every ambiguous message to capture; the real urges only showed up as blocked "not repo work" tasks in JARVIS
## Measurements
none: a behaviour fix with no metric; the steer exam's held-out rate is to be re-measured after the prompt change
## Why not caught
none: no test or gate covered a message that is neither a steer nor a request, and the rules text sent every ambiguous message to capture; the real urges only showed up as blocked "not repo work" tasks in JARVIS
## Lessons
- When a judgment is left to a rules sentence, put the outcome into the model reading already made for the same message and keep one plain sentence for the part that reading arrives too late for.
## Files touched
- plugin/tests/test_urge_is_no_task.py
- plugin/lib/sampo/steer.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/rules/foreman.md
- docs/map/files-lib-4.md
- plugin/evals/guard-force-push/prompt.md
- plugin/evals/guard-publish/prompt.md
- plugin/evals/intake-block/prompt.md
- plugin/evals/mid-task-capture/prompt.md
- plugin/evals/one-liner/prompt.md
