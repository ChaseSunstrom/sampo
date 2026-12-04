---
id: T-4659
type: CLEAN
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/smallcards.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_small_cards.py, plugin/tests/test_playbook_evals.py, docs/map/files-lib-4.md]
depends_on: []
source: followup
created: 2026-11-14T15:39:35Z
updated: 2026-11-14T23:32:07Z
builder_model: haiku
base: 12aa5c970b67e454f9ab5a81c3a78a910df4ceba
base_tree: 5854ad850707083315298eafa7f908948f54afc1
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-14T18:42:53Z
plan0_scope: []
builder_returned: 2026-11-14T19:09:56Z
lane_stop: merged 2026-11-14T22:27:00Z
verified: strong
unproven: [docs, meaning]
---
# T-2949 leftovers: brief files drafted before 2026-11-14 by the old default writer…
## Raw request
> T-2949 leftovers: brief files drafted before 2026-11-14 by the old default writer (possibly paid) are reused without a re-draft or a writer check; _draft_briefs' parameter 'book' receives the name; the variant tests live in test_playbook_evals.Small, not test_small_cards; variant() sets the module-global ms._THINK (not thread-safe)
## Interpretation
Reading 1 (chosen): four leftovers of T-2949 (landed today; read plugin/lib/sampo/smallcards.py: _variant_prompt, _draft_briefs, variant, _orig_eval). (a) brief files drafted before 2026-11-14 by the old default writer (possibly a paid model) are reused with no record of who wrote them: a draft carries its writer's name, and one with no writer or a writer that is not local is re-drafted by the local writer before it is scored. (b) _draft_briefs' parameter 'book' receives the name: rename it to what it holds, callers too. (c) the variant tests live in test_playbook_evals.Small: move them to the module that names the code (test_small_cards), keeping every test. (d) variant() sets the module-global ms._THINK, which two threads would share: pass the setting as an argument or hold it in a context manager that restores it, with a test that two variants in threads keep their own setting. Reading 2 (ruled out): delete all old drafts; that throws away local ones too. Reading 3 (ruled out): leave (d) because nothing threads today; the bench runs four requests at once.
## Assumptions (confidence)
## Acceptance criteria
- [x] a draft with no writer or a non-local writer is re-drafted locally before scoring, and two variants in threads keep their own think setting — verify with `python3 plugin/tests/run.py test_small_cards`
## Non-goals
No paid model call in code or tests; no change to how variants are scored; the exam packs are never read; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: smallcards.py and its tests, the models layer's own way to say a profile is local (grep how writer='local' is resolved in T-2949's code). Measure: a failing test for (a) (an old draft with no writer is re-drafted, call counted on a fake model) and for (d) first; then the moved tests and test_playbook_evals green. Likely outcome: about 50 lines; fails if: old drafts have no place for a writer field (then a sidecar line in the same file's header, said in the report). 2) only (a) and (d). Likely outcome: the two behaviour faults fixed; fails if: the naming and test placement keep misleading the next reader. 3) do less: (a) alone. Likely outcome: no paid-model text is reused; fails if: the thread fault bites the bench. Choice 1 (85%).
## Risks and rollback
Risk: old local drafts without a writer field are re-drafted once (local, free). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests for (a) and (d); the four changes; test_small_cards and test_playbook_evals green; map note if a function is added
## Resume here
<!-- auto -->
- 2026-11-14T18:47:27Z step 1/1: failing tests for (a) and (d); the four changes; test_small_cards and test_playbook_evals green; map note if a function is added
- git: worktree-agent-a0ea98702a082d5e6; 3 uncommitted: plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smallcards.py, plugin/tests/test_small_cards.py
- touched since last checkpoint: plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smallcards.py, plugin/tests/test_small_cards.py
## Docs impact
`docs/map/files-lib-4.md` smallcards line.
## Verification evidence
- (step 1) `sampo check --lock (linked tests, on the lane's start tree): python3 plugin/tests/run.py test_playbook_evals test_small_cards test_kalevala test_moons_scale && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 217 tests across 9 files. [64.64s] (5 linked) [ran] [tree 1b85d8da7087] [world c30dcdb9a4] (2026-11-14T18:45:40Z)
- (step 1) `python3 plugin/tests/run.py test_small_cards -k redrafted` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 8 at a time; slowest: Variant 0s; cpu 0.9 s) / FAILED (1 classes: test_small_cards.Variant) [ran] [tree f38c85f16675] [world c30dcdb9a4] (2026-11-14T18:46:15Z)
- (step 1) `python3 plugin/tests/run.py test_small_cards -k no_writer` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 8 at a time; slowest: Variant 0s; cpu 0.9 s) / FAILED (1 classes: test_small_cards.Variant) [ran] [tree f38c85f16675] [world c30dcdb9a4] (2026-11-14T18:46:20Z)
- (step 1) `python3 plugin/tests/run.py test_small_cards -k think_setting` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 8 at a time; slowest: Variant 0s; cpu 1.0 s) / FAILED (1 classes: test_small_cards.Variant) [ran] [tree f38c85f16675] [world c30dcdb9a4] (2026-11-14T18:46:23Z)
- (ac 1) `python3 plugin/tests/run.py test_small_cards` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree 9827458101ab] [world c30dcdb9a4] (2026-11-14T18:51:32Z)
- (step 2) `python3 plugin/tests/run.py test_small_cards -k Variant` → exit 0 · Ran 16 tests in 2.4s (2 jobs, 8 at a time; slowest: Variant 1s, SmallVariant 1s; cpu 1.8 s) / OK [ran] [tree 4b1de31e74cd] [world c30dcdb9a4] (2026-11-14T19:04:03Z)
- (step 2) `python3 plugin/tests/run.py test_playbook_evals test_moons_scale` → exit 0 · Ran 16 tests in 5.4s (2 jobs, 8 at a time; slowest: Catalogue 1s, Wilder 0s; cpu 5.2 s); 104 more green in the cache / OK [ran] [tree e151bc2d78ae] [world c30dcdb9a4] (2026-11-14T19:08:17Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 126 tests in 17.9s (51 jobs, 8 at a time; slowest: SuiteSlot.test_the_switch_skips_the_slot_and_a_wait_runs_out_beside_the_holder 9s, Looking 8s, Ship 5s; cpu 39.4 s); 418 more green in the cache / OK [ran] [tree e151bc2d78ae] [world c30dcdb9a4] (2026-11-14T19:09:27Z)
- (audit self) `smallcards.py and moonscale.py diff read from the main checkout: _ask takes think per call (the global is no longer flipped by a variant), brief files record their writer and one no local writer drafted is drafted again (the only caller passes writer=local, so no paid call and no endless re-draft), the original's booked row is keyed on the brief set too; six variant tests moved to test_small_cards` → pass: test_small_cards, test_playbook_evals, test_moons_scale green in the lane (three new tests red first) [tree 1b85d8da7087] (2026-11-14T19:13:42Z)
- (audit intent) `asked: the four leftovers of T-2949` → pass: all four; each playbook's original is measured once more after the upgrade (local calls only) [tree 1b85d8da7087] (2026-11-14T19:13:42Z)
- (ac 1) `python3 plugin/tests/run.py test_small_cards` → exit 0 · Ran 10 tests in 7.6s (1 jobs, 8 at a time; slowest: Variant 1s; cpu 5.2 s); 42 more green in the cache / OK [ran] [tree eb8f8b4c8578] [world c30dcdb9a4] (2026-11-14T22:27:23Z)
- (step 1) `python3 plugin/tests/run.py test_small_cards -k think_setting` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 8 at a time; slowest: Variant 1s; cpu 1.0 s) / OK [ran] [tree eb8f8b4c8578] [world c30dcdb9a4] (2026-11-14T22:27:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 48554f627)` → as recorded before the merge, after lane tip 48554f627 [tree eb8f8b4c8578] (2026-11-14T22:27:23Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 48554f627)` → as recorded before the merge, after lane tip 48554f627 [tree eb8f8b4c8578] (2026-11-14T22:27:23Z)
## Log
- 2026-11-14T15:39:35Z created
- 2026-11-14T18:42:37Z planned: it has criteria and steps
- 2026-11-14T18:42:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4659.builder.md
- 2026-11-14T18:42:53Z focused
- 2026-11-14T18:42:53Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-14T18:44:18Z set scope=['plugin/lib/sampo/smallcards.py', 'plugin/lib/sampo/moonscale.py', 'plugin/tests/test_small_cards.py', 'plugin/tests/test_playbook_evals.py']
- 2026-11-14T19:07:17Z set scope=['plugin/lib/sampo/smallcards.py', 'plugin/lib/sampo/moonscale.py', 'plugin/tests/test_small_cards.py', 'plugin/tests/test_playbook_evals.py', 'docs/map/files-lib-4.md']
- 2026-11-14T19:07:18Z scope widened: docs/map/files-lib-4.md, the smallcards map line describes the new brief-file writer and briefs_sha rules (DOCS for this change)
- 2026-11-14T19:09:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T19:13:43Z left: grow() still writes the module-global think setting (two grow runs in threads can race); the threading test leans on 5 s event timeouts and may fail on a loaded machine
- 2026-11-14T22:27:00Z merged worktree-agent-a0ea98702a082d5e6 in merge train
- 2026-11-14T22:27:39Z done
- 2026-11-14T22:27:47Z committed c0dab379f (1 file)
- 2026-11-14T22:27:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0ea98702a082d5e6
- 2026-11-14T23:32:07Z not reverted: test_migrate.Migrate already fail on 042be3c13's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-2949 [FIX M, done, 2 steps] Small-model playbook variants are scored on checks the writer never saw, drafted only by a local model, against an original keyed by its te…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Close fields
CHANGELOG: Variant cards and their brief drafts no longer share the think setting, and a brief file a paid writer made is drafted again by the local writer (T-4659).
TITLE: Variant card and brief drafts stop leaking into the shared think setting and reuse (T-4659)
LESSON: A per-call setting goes in as an argument, not a module global that another call can read mid-flight.
NUMBERS: none: a correctness fix with no throughput target; behaviour is locked by the tests above.
DOCS: `docs/map/files-lib-4.md` smallcards line.
WHY-NOT-CAUGHT: none: the shared global only shows when two calls overlap, and no test ran two at once until the threading test.
## Measurements
none: a correctness fix with no throughput target; behaviour is locked by the tests above.
## Why not caught
none: the shared global only shows when two calls overlap, and no test ran two at once until the threading test.
## Lessons
- A per-call setting goes in as an argument, not a module global that another call can read mid-flight.
## Files touched
- plugin/tests/test_small_cards.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/smallcards.py
- plugin/tests/test_playbook_evals.py
- docs/map/files-lib-4.md
