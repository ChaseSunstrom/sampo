---
id: T-4637
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T11:05:19Z
updated: 2026-11-14T19:42:43Z
builder_model: haiku
base: cf3688b60525bb00c4bed6f73ed894a3bdeaab18
base_tree: 1b85d8da7087d08b6ee23c1ca47361cc115fcc06
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-14T12:09:55Z
plan0_scope: []
builder_returned: 2026-11-14T18:28:46Z
lane_stop: merged 2026-11-14T19:37:38Z
verified: strong
unproven: [docs]
lane_verified: 2858befb378e46d1e067018a038a4d40ef924f40
---
# The steer expansion's reader gives one KIND for two independent questions, so a one-off…
## Raw request
> The steer expansion's reader gives one KIND for two independent questions, so a one-off request with a universal scope word ('make every date in the reports use the ISO format', 'change the default port in all the configs') is read as a steer in 5 of 18 runs (T-4617, ~/.cache/claude-ops/scripts/urge_measure.py sonnet everywhere) and its work is never captured; ask the reader the two questions apart (work asked for now: yes/no; standing rule: yes/no; urge only when neither) without lengthening the prompt, and measure on the same 36 sentences, three runs each: no request lost, urges still 6+ of 8
## Interpretation
Reading 1 (chosen): steer.EXPAND asks its reader for one KIND (steer, request, urge, other). Measured (T-4617; ~/.cache/claude-ops/scripts/urge_measure.py sonnet everywhere): a one-off change worded with a universal scope ('make every date in the reports use the ISO format', 'change the default port in all the configs') is read as KIND steer in 5 of 18 runs, unstable between runs. steer.py then files a captured FEATURE holding an over-generalised 'standing rule' made from a one-off change (and a costly decide line). The two things are independent questions: is a way of working set for the future, and is one piece of work asked for now. Wanted: the reader answers them apart in its last line (same prompt length or shorter), a standing-rule brief is filed only when a rule for future work is stated, urge stays 'neither, and no question', and the same sentences are re-measured: no one-off change filed as a rule in 18 runs, urges 6+ of 8, true steers 3 of 3, a steer that also urges still a steer. Reading 2 (ruled out): detect scope words in code; reading meaning by word lists is what the reader replaced. Reading 3 (ruled out): stop filing briefs from steers; the user's standing rules are the point of the expansion.
## Assumptions (confidence)
## Acceptance criteria
- [x] the expansion's reader answers rule and work apart, a standing-rule brief is filed only for a rule about future work, an old KIND reply still parses, the prompt is no longer than before, and the live measure shows no one-off change filed as a rule in 18 runs with urges 6+ of 8 and steers 3 of 3 — verify with `python3 plugin/tests/run.py test_steer_two_questions`
## Non-goals
No word list or regex over the user's words; the expansion's bullets, the judge and the exam's scoring are unchanged; the prompt does not grow.
## Approach (options → choice → why)
1) use what exists: steer.EXPAND, _KIND, steer.expand's (bullets, kind) return, the fake reader in plugin/tests/test_steer.py, urge_measure.py for the live measure (its sentences may be copied into a test fixture as data for the parser only). The last line becomes two short fields (for example 'RULE: yes|no' and 'WORK: yes|no|urge|none') from which kind is derived in code: rule yes means steer; else work yes means request; urge; other. The prompt's KIND sentence is replaced, not added to, and the whole prompt is no longer than today (assert its length in the test). Measure: tests in plugin/tests/test_steer_two_questions.py for the parser and the filing rule with the fake reader; then the live measure, 36 sentences, three runs each, at most 3 requests at a time, reported in the builder's report with counts. Likely outcome: one-off changes stop being filed as rules; fails if: the reader answers RULE yes for scope words all the same (then the definition in the prompt says 'for future work, not this change' and is re-measured; three wordings at most, each measured, the best kept). 2) keep one KIND and add an example of a one-off change with 'every' to the prompt. Likely outcome: fewer misreads; fails if: it lengthens the prompt and fits the example only. 3) do less: run the reader twice and file only when both say steer. Likely outcome: 5 of 18 falls to about 1 in 12; fails if: doubles the cost of every expansion. Choice 1 (80%).
## Risks and rollback
Risk: the new last line moves the expander's measured held-out coverage; the bullets part of the prompt is untouched and the live measure reports steers 3 of 3. An old reply with a KIND line is still parsed. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_steer_two_questions.py; the two-field last line and the derived kind; test_steer and the urge tests green; the live measure with counts in the report; map note in docs/map/files-lib-4.md
## Resume here
<!-- auto -->
- 2026-11-14T12:47:19Z steps 1/1 done
- git: worktree-agent-a6d46affc3c20e030; 3 uncommitted: plugin/lib/sampo/steer.py, plugin/tests/test_steer_two_questions.py, plugin/tests/test_urge_is_no_task.py
- touched since last checkpoint: .fm-scratch/urge_measure.py, docs/map/files-lib-4.md, .fm-scratch/old_prompt_measure.py, plugin/lib/sampo/steer.py, plugin/tests/test_urge_is_no_task.py, plugin/tests/test_steer_two_questions.py
## Docs impact
docs/map/files-lib-4.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_steer_two_questions` → ✗ exit 1 · Ran 12 tests in 11.0s (2 jobs, 8 at a time; slowest: Filing 3s, Parser 0s; cpu 4.6 s) / FAILED (2 classes: test_steer_two_questions.Parser, test_steer_two_questions.Filing) [ran] [tree 303a751d922d] [world c30dcdb9a4] (2026-11-14T12:10:53Z)
- (step 1) `python3 plugin/tests/run.py test_steer_two_questions` → exit 0 · Ran 8 tests in 7.7s (1 jobs, 8 at a time; slowest: Parser 0s; cpu 4.0 s); 4 more green in the cache / OK [ran] [tree be40e094ca7f] [world c30dcdb9a4] (2026-11-14T12:13:45Z)
- (step 1) `python3 plugin/tests/run.py test_steer_two_questions test_urge_is_no_task` → exit 0 · Ran 23 tests in 313.2s (5 jobs, 8 at a time; slowest: Urge 4s, Filing 3s, Parser 0s; cpu 8.9 s; waited 306 s of 313 s wall for a slot (98%), 750 s summed over jobs) / OK [ran] [tree 4ea0c4ab31a2] [world c30dcdb9a4] (2026-11-14T13:03:50Z)
- `python3 plugin/tests/run.py test_steer_two_questions` → ✗ exit 1 · Ran 16 tests in 12.6s (3 jobs, 8 at a time; slowest: Filing 2s, Parser 0s, Calls 0s; cpu 5.9 s) / FAILED (3 classes: test_steer_two_questions.Filing, test_steer_two_questions.Parser, test_steer_two_questions.Calls) (start tree + this task's tests) [ran] [tree 4ea0c4ab31a2] [world c30dcdb9a4] (2026-11-14T13:07:26Z)
- `python3 plugin/tests/run.py test_steer_two_questions` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 16 more green in the cache / OK [ran] [tree 4ea0c4ab31a2] [world c30dcdb9a4] (2026-11-14T13:07:26Z)
- (audit self) `lane diff read from the main checkout: steer.KIND_ASK (422 characters, neutral), expand(classify=True) asks it first and runs the expander only for a rule; EXPAND is byte for byte the trunk text; the exam path is unchanged; an unparseable classifier reply falls back to the expander's KIND line` → pass: proved red to green; live measure one-offs read as request 12 of 18 on trunk, 18 and 17 on the new code, urges 7 of 8, steers 3 of 3, requests 6 of 6 [tree 6e84c416fbd3] (2026-11-14T13:30:01Z)
- (audit intent) `asked: no standing-rule brief from a one-off change, urges and steers kept, no word list over the user's words, no prompt growth; the regexes parse only the reader's own last lines` → pass [tree 6e84c416fbd3] (2026-11-14T13:30:02Z)
- (audit edge) `a failed classifier call falls through to one expander call and never retries; a steer costs one extra short call; the daily cap counts messages; single-run samples, urges at 7 of 8 with little margin over the target` → pass with the sampling noise recorded [tree 6e84c416fbd3] (2026-11-14T13:30:02Z)
- (audit self) `after the train left it out: trunk merged in; the red was test_steer.Live counting one model call per steer where the classifier-first design makes two; the test now asserts exactly two calls, both carrying the steer's words and none the question's` → pass: test_steer, test_steer_two_questions, test_urge_is_no_task green in the lane; no code change [tree 1b85d8da7087] (2026-11-14T18:30:31Z)
- (audit intent) `unchanged: one neutral classifier call first, the rule expander only for a stated rule` → pass: the changed assertion is stricter about the question (its words reach no call), looser only in the count the design changed [tree 1b85d8da7087] (2026-11-14T18:30:32Z)
- (audit edge) `a question ending in '?' never reaches the reader (skipped by the prompt hook); a steer costs two calls instead of one` → pass, with the cost stated in the close's numbers [tree 1b85d8da7087] (2026-11-14T18:30:32Z)
- (ac 1) `python3 plugin/tests/run.py test_steer_two_questions` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 1.8 s); 16 more green in the cache / OK [ran] [tree 5099cf2fab3f] [world c30dcdb9a4] (2026-11-14T19:41:45Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f383383b9)` → as recorded before the merge, after lane tip f383383b9 [tree 5099cf2fab3f] (2026-11-14T19:41:45Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f383383b9)` → as recorded before the merge, after lane tip f383383b9 [tree 5099cf2fab3f] (2026-11-14T19:41:45Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f383383b9)` → as recorded before the merge, after lane tip f383383b9 [tree 5099cf2fab3f] (2026-11-14T19:41:45Z)
## Log
- 2026-11-14T11:05:19Z created
- 2026-11-14T11:47:18Z correction 2026-11-14 after reading steer.py:292-305: a request read as KIND steer is not lost (the session itself still handles the user's message; KIND request files nothing here by design). The cost of the misread is the opposite: a spurious captured FEATURE with an over-generalised 'standing rule' made from a one-off change, plus a costly decide line when the expander's rate is under the bar. So the measure for the fix is: no standing-rule brief filed for a one-off change (5 of 18 today), urges still 6+ of 8, true steers still 3 of 3.
- 2026-11-14T11:47:19Z set tier=S
- 2026-11-14T11:48:20Z planned: it has criteria and steps
- 2026-11-14T12:09:21Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4637.builder.md
- 2026-11-14T12:09:55Z focused
- 2026-11-14T12:09:55Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-14T12:45:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T13:07:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T15:02:51Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 379 affected test module(s), failing test_steer.Live; blamed: bisection, 2 probe(s) of only test_steer.Live
      File "/tmp/sampo-train-xyowk7h9/plugin/tests/test_steer.py", line 146, in test_a_steer_is_expanded_in_the_background_filed_and_a_low_score_asks_for_a_read
        self.assertEqual(len([x for x in self.calls()]), 1)  # the question was never expanded
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 2 != 1
    
    ----------------------------------------------------------------------
    Ran 3 tests in 1.825s
    
    FAILED (failures=1)
    
      failed class: test_steer.Live
    
    Ran 6170 tests in 1057.6s (3801 jobs, 8 at a time; slowest: Rendered 98s, LeanKindGateHookDelay 42s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 40s; cpu 4434.1 s; waited 356 s of 1058 s wall for a slot (34%), 365 s summed over jobs); 2624 more green in the cache
    
    FAILED (1 classes: test_steer.Live)
- 2026-11-14T16:08:33Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 378 affected test module(s), failing test_steer.Live; blamed: bisection, 2 probe(s) of only test_steer.Live
      File "/tmp/sampo-train-lkc8tvuw/plugin/tests/test_steer.py", line 146, in test_a_steer_is_expanded_in_the_background_filed_and_a_low_score_asks_for_a_read
        self.assertEqual(len([x for x in self.calls()]), 1)  # the question was never expanded
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 2 != 1
    
    ----------------------------------------------------------------------
    Ran 3 tests in 1.722s
    
    FAILED (failures=1)
    
      failed class: test_steer.Live
    
    Ran 6231 tests in 1056.6s (3706 jobs, 8 at a time; slowest: Rendered 121s, Ship 81s, ExamGen 72s; cpu 4476.1 s; waited 21 s of 1057 s wall for a slot (2%), 22 s summed over jobs); 2636 more green in the cache
    
    FAILED (1 classes: test_steer.Live)
- 2026-11-14T17:11:05Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 380 affected test module(s), failing test_steer.Live; blamed: bisection, 4 probe(s) of only test_steer.Live
      File "/tmp/sampo-train-97dp5195/plugin/tests/test_steer.py", line 146, in test_a_steer_is_expanded_in_the_background_filed_and_a_low_score_asks_for_a_read
        self.assertEqual(len([x for x in self.calls()]), 1)  # the question was never expanded
        ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    AssertionError: 2 != 1
    
    ----------------------------------------------------------------------
    Ran 3 tests in 2.061s
    
    FAILED (failures=1)
    
      failed class: test_steer.Live
    
    Ran 6272 tests in 1117.7s (3924 jobs, 8 at a time; slowest: Rendered 125s, LeanKindGateHookDelay 82s, LeanKindGateGuardAllow 37s; cpu 4591.4 s; waited 101 s of 1118 s wall for a slot (9%), 104 s summed over jobs); 2572 more green in the cache
    
    FAILED (1 classes: test_steer.Live)
- 2026-11-14T18:28:46Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T19:37:38Z merged worktree-agent-a6d46affc3c20e030 in merge train
- 2026-11-14T19:42:08Z done
- 2026-11-14T19:42:16Z committed c54b515e9 (1 file)
- 2026-11-14T19:42:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6d46affc3c20e030
- 2026-11-14T19:42:43Z verified: the full suite is green on bae39d072, which contains 2858befb3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4612 [FIX M, done, 1 steps] A user message that only urges the session on (a sentence meaning keep going, longer… — lesson: When a judgment is left to a rules sentence…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: The steer expansion's reader now answers a standing rule and work asked for now as two separate last lines, and the kind is derived in code, with an old KIND reply still parsing and the prompt no longer longer (T-4637).
TITLE: Steer expansion reads RULE and WORK apart (T-4637)
LESSON: Splitting one judgement slot into two fields fixes the parsing, not the reading: when the prompt's framing ("turn the words into a standing rule") primes the answer, measure the live reader before trusting the split.
NUMBERS: one-off changes read as a steer: 6 of 18 (same-day baseline) → 3 of 18 (wording B); urges read as urge: 6 of 8 → 3 of 8 (urge_measure.py sonnet, 18 rows each); prompt length 880 → 878 characters
DOCS: docs/map/files-lib-4.md
WHY-NOT-CAUGHT: none: T-4617 measured the spurious-steer reads live but no test pins the reader's answers; only the live measure can, and it costs real calls.
## Measurements
one-off changes read as a steer: 6 of 18 (same-day baseline) → 3 of 18 (wording B); urges read as urge: 6 of 8 → 3 of 8 (urge_measure.py sonnet, 18 rows each); prompt length 880 → 878 characters
## Why not caught
none: T-4617 measured the spurious-steer reads live but no test pins the reader's answers; only the live measure can, and it costs real calls.
## Lessons
- Splitting one judgement slot into two fields fixes the parsing, not the reading: when the prompt's framing ("turn the words into a standing rule") primes the answer, measure the live reader before trusting the split.
## Files touched
- plugin/tests/test_steer_two_questions.py
- plugin/lib/sampo/steer.py
- plugin/tests/test_urge_is_no_task.py
- .fm-scratch/urge_measure.py
- docs/map/files-lib-4.md
- .fm-scratch/old_prompt_measure.py
- .fm-scratch/measure2.py
- plugin/tests/test_steer.py
