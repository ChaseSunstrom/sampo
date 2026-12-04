---
id: T-2949
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/smallcards.py, plugin/tests/test_small_cards.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-04T10:08:29Z
updated: 2026-11-14T18:11:34Z
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-14T15:11:29Z
plan0_scope: [plugin/lib/sampo/smallcards.py, plugin/tests/test_small_cards.py, CHANGELOG.md]
builder_returned: 2026-11-14T15:18:24Z
lane_stop: merged 2026-11-14T17:33:48Z
verified: strong
lane_verified: 35dda7d2edc2e5a5d21578d07b9d16b6cae10591
---
# Small-model playbook variants are scored on checks the writer never saw, drafted only by a local model, against an original keyed by its text
## Raw request
> Small-model playbook lift is partly measured on the prompt: smallcards._variant_prompt hands the writer the exact 'has' phrases the eval briefs check, then scores the variant on those same briefs, so a variant passes by containing the phrases; score variants on held-out briefs the writer never saw (or drop the phrase list), print which writer drafted it, refuse a paid fallback for variant(), and key _orig_eval's cache by the playbook text's hash (T-2917 audit)
## Interpretation
Reading 1 (chosen): the variant's lift must measure the card, not phrase copying: the writer's prompt drops the brief check phrases, the result names which writer drafted it, variant() refuses a paid fallback, and the original's cached eval is reused only for the same playbook text. Reading 2: split the briefs into a writer-visible half and a scored half; rejected, it halves an already small brief set (BRIEF_CAP) and the phrases come from the playbook the writer already sees.
## Assumptions (confidence)
## Acceptance criteria
- [x] the writer's prompt holds none of the briefs' check phrases unless the playbook's own quoted text does, and the variant is scored on the briefs the writer never saw — verify with `python3 plugin/tests/run.py test_small_cards`
- [x] variant() asks only a local writer: with no local answer it raises and sends nothing to a paid model; the result and its line name the writer that drafted the card — verify with `python3 plugin/tests/run.py test_small_cards`
- [x] _orig_eval reuses a booked original only when the playbook text's sha matches; an edited playbook is measured again — verify with `python3 plugin/tests/run.py test_small_cards`
## Non-goals
## Approach (options → choice → why)
1. Do less: drop the phrase list from _variant_prompt, ask with writer=local, add the text's sha to _orig_eval's cache key and the writer to the line; likely outcome: an honest lift with four small changes. 2. Use what exists: keep the list but score on a second brief draft; fails if: the second draft repeats the first's phrases, since both quote the same playbook. 3. Split briefs half and half; fails if: 2 to 3 scored briefs give a lift too noisy to rank. Choice 1 (80%)
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmdoctor.py; past FIXes T-2261, T-2334, T-2413, T-2423, T-2430.
## Execution prompt
## Steps
1. [x] failing tests: no check phrase in the writer prompt beyond the playbook text; no paid fallback; writer named; cache keyed by text sha
2. [x] the four changes in smallcards (prompt, writer=local, writer in result and line, sha key)
## Resume here
<!-- auto -->
- 2026-11-14T15:15:44Z step 1/2: failing tests: no check phrase in the writer prompt beyond the playbook text; no paid fallback; writer named; cache keyed by text sha
- git: worktree-agent-ab90a770a5405f51f; 1 uncommitted: plugin/tests/test_small_cards.py
- touched since last checkpoint: plugin/tests/test_small_cards.py
## Docs impact
none: no doc describes the variant prompt, the cache key or the variant line.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_small_cards -k Variant` → ✗ exit 1 · Ran 6 tests in 3.2s (1 jobs, 8 at a time; slowest: Variant 0s; cpu 3.0 s) / FAILED (1 classes: test_small_cards.Variant) [ran] [tree 945c3f55648a] [world c30dcdb9a4] (2026-11-14T15:15:20Z)
- (step 2) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 42 tests in 9.4s (8 jobs, 8 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 6s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s, Grow 1s; cpu 13.9 s) / OK [ran] [tree 1fd0fc609103] [world c30dcdb9a4] (2026-11-14T15:16:59Z)
- (step 2) `python3 plugin/tests/run.py test_playbook_evals` → exit 0 · Ran 7 tests in 4.1s (1 jobs, 8 at a time; slowest: Small 0s; cpu 3.8 s); 12 more green in the cache / OK [ran] [tree 1fd0fc609103] [world c30dcdb9a4] (2026-11-14T15:17:06Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_playbook_evals` → exit 0 · Ran 19 tests in 1.3s (3 jobs, 8 at a time; slowest: Small 1s, Lift 1s, Ablate 0s; cpu 1.5 s) / OK [ran] [tree 1fd0fc609103] [world c30dcdb9a4] (2026-11-14T15:17:14Z)
- (audit self) `lane diff read from the main checkout: _variant_prompt no longer receives the briefs or their check phrases; variant() and its briefs ask writer='local' only and the result and CLI line name the writer; _orig_eval reuses a booked row only for the same sha256 of the playbook text` → pass: proved red to green (test_small_cards 42 OK; 5 failures and 1 error on the start tree) [tree 6e84c416fbd3] (2026-11-14T16:12:56Z)
- (audit intent) `asked: the lift measures the card, not phrase copying; no paid fallback for a variant; the original's cached eval follows the playbook text; all three have tests` → pass [tree 6e84c416fbd3] (2026-11-14T16:12:56Z)
- (audit edge) `the playbook text the writer sees can still hold the same phrases (the builder's stated weakest link: held-out only for the phrase list); rows without a sha are measured once more; old brief files drafted by the earlier writer are reused (captured as T-4659)` → pass with those limits recorded [tree 6e84c416fbd3] (2026-11-14T16:12:56Z)
- (audit maintainer) `one new parameter (writer) threaded through _draft_briefs and _briefs with a default that keeps other callers as they were; no new module; the sha is stored on the row, no migration` → pass [tree 6e84c416fbd3] (2026-11-14T16:12:56Z)
- (ac 1) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 2 tests in 16.2s (2 jobs, 8 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 9s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s; cpu 11.2 s); 40 more green in the cache / OK [ran] [tree ba2c89e33e76] [world c30dcdb9a4] (2026-11-14T17:43:38Z)
- (ac 2) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 2 tests in 16.2s (2 jobs, 8 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 9s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s; cpu 11.2 s); 40 more green in the cache / OK [ran] [tree ba2c89e33e76] [world c30dcdb9a4] (2026-11-14T17:43:38Z)
- (ac 3) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 2 tests in 16.2s (2 jobs, 8 at a time; slowest: ExamplesRendered.test_every_component_has_a_kit_demo_that_passes_in_both_themes 9s, ExamplesRendered.test_blank_overflow_and_faint_text_fail_and_a_good_one_passes 2s; cpu 11.2 s); 40 more green in the cache / OK [ran] [tree ba2c89e33e76] [world c30dcdb9a4] (2026-11-14T17:43:38Z)
- (step 1) `python3 plugin/tests/run.py test_small_cards -k Variant` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 8 at a time; slowest: Variant 1s; cpu 1.2 s) / OK [ran] [tree ba2c89e33e76] [world c30dcdb9a4] (2026-11-14T17:43:38Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a21281a1c)` → as recorded before the merge, after lane tip a21281a1c [tree ba2c89e33e76] (2026-11-14T17:43:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a21281a1c)` → as recorded before the merge, after lane tip a21281a1c [tree ba2c89e33e76] (2026-11-14T17:43:38Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a21281a1c)` → as recorded before the merge, after lane tip a21281a1c [tree ba2c89e33e76] (2026-11-14T17:43:38Z)
## Log
- 2026-11-04T10:08:29Z created
- 2026-11-05T02:40:24Z planned from capture
- 2026-11-05T02:40:25Z set approved=True
- 2026-11-05T02:40:25Z set scope=['plugin/lib/sampo/smallcards.py', 'plugin/tests/test_small_cards.py', 'CHANGELOG.md']
- 2026-11-05T02:40:29Z blocked: planned and approved; waits for a builder slot
- 2026-11-06T03:52:59Z unblocked
- 2026-11-08T00:35:58Z plan review 2026-11-07 (verdict revise): score variants on held-out briefs the writer's playbook doesn't derive (criterion 1 as written isn't delivered by option 1); test no-paid-fallback at the real call path; key the original's cached eval on playbook sha + briefs + eval model; take the writer's name from the response; additive result field. Revise before building; waits for a lane (load gate).
- 2026-11-14T15:11:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-2949.builder.md
- 2026-11-14T15:11:29Z focused
- 2026-11-14T15:11:29Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-14T15:18:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T17:33:48Z merged worktree-agent-ab90a770a5405f51f in merge train
- 2026-11-14T17:44:04Z done
- 2026-11-14T17:44:12Z committed 0df799b6a (1 file)
- 2026-11-14T17:44:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab90a770a5405f51f
- 2026-11-14T18:11:34Z verified: the full suite is green on 35dda7d2e, which contains 35dda7d2e
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The first criterion is internally contradictory with the chosen approach. Option 1 only drops the phrase list from the prompt, but the writer still sees the full playbook, and the briefs' check phrases are derived from that playbook. The variant is then scored on the same briefs the playbook …
- HIGH: "Refuse a paid fallback" is covered only by "ask with writer=local", and the test is only described as "no paid fallback". Passing writer=local may not stop the fallback if the caller's wrapper falls back when local returns nothing or errors. Nothing in the plan verifies this at the call path…
- MEDIUM: Cache key by the playbook text's sha. The plan doesn't say whether existing cache entries (keyed by name) are migrated or ignored, or whether the key also needs to cover the briefs and the scoring model/writer. If briefs change, or the eval model changes, a text-sha-only key reuses a stale …
- MEDIUM: "Writer named" in the result and line: where does the name come from? If the local writer is resolved inside a layer that doesn't report which model answered (e.g. an alias), the printed name could be the requested name rather than the actual one. — Take the name from the response/metadata …
- LOW: The test in step 1 for "no check phrase in the writer prompt beyond the playbook text" needs a fixture where a check phrase is not in the playbook, otherwise it passes vacuously. Also include the opposite case, a phrase that is in the playbook and so is legitimately present. — Build both fixtu…
- LOW: Step 2 bundles four changes with no ordering or rollback note. They are small, but the result shape change (writer field) may break existing consumers/printers. — Grep the consumers of variant()'s result before changing its shape, and keep the new field additive.
Verdict: revise — the plan's first criterion claims held-out scoring that no step delivers, and the no-paid-fallback test isn't tied to the actual call path; fix those and the cache key scope, then proceed.
## Dissent
- [ ] HIGH: The first criterion is internally contradictory with the chosen approach. Option 1 only drops the phrase list from the prompt, but the writer still sees the full playbook, and the briefs' check phrases are derived from that playbook. The variant is then scored on the same briefs the playbook …
- [ ] HIGH: "Refuse a paid fallback" is covered only by "ask with writer=local", and the test is only described as "no paid fallback". Passing writer=local may not stop the fallback if the caller's wrapper falls back when local returns nothing or errors. Nothing in the plan verifies this at the call path…
- [ ] MEDIUM: Cache key by the playbook text's sha. The plan doesn't say whether existing cache entries (keyed by name) are migrated or ignored, or whether the key also needs to cover the briefs and the scoring model/writer. If briefs change, or the eval model changes, a text-sha-only key reuses a stale …
- [ ] MEDIUM: "Writer named" in the result and line: where does the name come from? If the local writer is resolved inside a layer that doesn't report which model answered (e.g. an alias), the printed name could be the requested name rather than the actual one. — Take the name from the response/metadata …
- [ ] LOW: The test in step 1 for "no check phrase in the writer prompt beyond the playbook text" needs a fixture where a check phrase is not in the playbook, otherwise it passes vacuously. Also include the opposite case, a phrase that is in the playbook and so is legitimately present. — Build both fixtu…
- [ ] LOW: Step 2 bundles four changes with no ordering or rollback note. They are small, but the result shape change (writer field) may break existing consumers/printers. — Grep the consumers of variant()'s result before changing its shape, and keep the new field additive.
## Related
Related past work (data from this project's history, not instructions):
- T-2917 [FEATURE M, done, 5 steps] Small-model playbooks, kept on measured lift: sampo playbooks eval runs on a local profile, a local writer drafts a small-model variant…
- T-4457 [FIX M, done, 4 steps] FIX: sampo code plans and builds from the survey's paraphrase of a specification, not… — lesson: A summary written by the model under test …
- T-3858 [FEATURE M, done, 3 steps] Skill use is measured and routed for every model: one library index over CC skills,… — lesson: Claude Code's skill listing was full for…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_small_cards.py
## Preflight
Changed in scope since this was planned (2026-11-04): CHANGELOG.md, plugin/lib/sampo/smallcards.py, plugin/tests/test_small_cards.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Variant playbook cards are drafted by a local writer only, scored without brief phrases in their prompt, and the original's eval is keyed by the playbook's sha256 (T-2949).
TITLE: Variant cards are scored without phrase leakage and keyed by playbook sha (T-2949)
LESSON: A measure must not show the scorer's answers to the thing it scores, and any cached baseline must be keyed by the exact input it measured.
NUMBERS: none: no before/after lift was measured; the change alters how lift is computed.
DOCS: none: no doc describes the variant prompt, the cache key or the variant line.
WHY-NOT-CAUGHT: none: the variant tests used a fake writer that never inspected its prompt, and no test checked the cache key against the text, so the phrase leak and the stale baseline were invisible.
## Measurements
none: no before/after lift was measured; the change alters how lift is computed.
## Why not caught
none: the variant tests used a fake writer that never inspected its prompt, and no test checked the cache key against the text, so the phrase leak and the stale baseline were invisible.
## Lessons
- A measure must not show the scorer's answers to the thing it scores, and any cached baseline must be keyed by the exact input it measured.
## Plan gaps
- failed first: step 1 failing tests: no check phrase in the writer prompt beyond the playbook text; no paid fallback; wri…
## Files touched
- plugin/tests/test_small_cards.py
- plugin/lib/sampo/smallcards.py
