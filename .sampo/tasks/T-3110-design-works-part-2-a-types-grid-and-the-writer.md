---
id: T-3110
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-05T03:08:02Z
updated: 2026-11-22T18:35:36Z
inferred_deps: [T-3104]
inferred_why: T-3104: named in its request
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:47:20Z
plan0_scope: []
reviewed_tip: 357488299124d7cb7e69dab52c8cca2c7f500e4d
lane_stop: merged 2026-11-21T21:02:58Z
verified: strong
unproven: [docs]
---
# Design works part 2: a types grid and the writer loop: best of N, critique of the render, revise, pairwise rank (T-3104)
## Raw request
> Design works part 2: a types grid and the writer loop: best of N, critique of the render, revise, pairwise rank (T-3104)
## Interpretation
Reading 1 (chosen): works.py already has part 1 (inspect, render, gates, duplicates, cmd_works check at plugin/lib/sampo/works.py:318,670,889); build part 2 in a new module plugin/lib/sampo/worksgrow.py: a grid (type x subject x style x technique, styles from the taste: crafted, detailed, lit, animated, never cartoonish), thinnest cell first, per cell the writer (opus) drafts N, each is checked and rendered through works.inspect/_render_all, a critique of the render names concrete defects (advice only), up to K revise rounds, survivors ranked pairwise, best kept in a JSONL store with writer, rounds, gate numbers, rank; a cell whose candidates all fail keeps nothing; wired as sampo works grow --grid works --target N. All with injectable fake writer, renderer and critic. Reading 2 (ruled out): one draft per cell, because single drafts are uneven and fixable defects get thrown away.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo works grow --grid works --target N fills thinnest cells with best-of-N, critique-and-revise rounds and a pairwise rank; each kept work records its writer, rounds, gate numbers and rank, and a cell whose candidates all fail keeps nothing — verify with `python3 plugin/tests/run.py test_design_works test_works_grow`
## Non-goals
## Approach (options → choice → why)
1) use what exists: reuse moonscale thinnest-first pick/counts shape and works.inspect/render gates, new module worksgrow.py plus a small cli hook; likely outcome: kept works that pass gates after revision. 2) do less: best of N without critique; fails if: fixable defects (clipped wing, muddy contrast) are thrown away instead of fixed. 3) critique by text only; fails if: the writer cannot see what its SVG looks like. Choice 1 (85%): the machinery exists, only the loop and store are new.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_design_works.py, docs/map/files-lib-3.md, CHANGELOG.md, plugin/lib/sampo/smallcards.py, plugin/lib/sampo/design.py; past FIXes T-3226.
## Execution prompt
## Steps
1. [x] failing tests with a fake writer and fake renders
2. [x] the grid, the loop and the store
## Resume here
<!-- auto -->
- 2026-11-18T22:59:16Z step 1/2: failing tests with a fake writer and fake renders
- git: worktree-wf_0b99caae-e70-45; 2 uncommitted: plugin/lib/sampo/worksgrow.py, plugin/tests/test_works_grow.py
- touched since last checkpoint: plugin/lib/sampo/worksgrow.py
## Docs impact
MASTER.md, docs/map/files-lib-4.md, CLI help for `works
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_works_grow` → ✗ exit 1 · Ran 25 tests in 34.7s (4 jobs, 8 at a time; slowest: TheLoop 2s, Reading 1s, TheGrid 1s; cpu 3.7 s; waited 27 s of 35 s wall for a slot (77%), 87 s summed over jobs) / FAILED (4 classes: test_works_grow.TheLoop, test_works_grow.TheVerb, test_works_grow.Reading, test_works_grow.TheGrid) [ran] [tree b7e1f7e5f367] [world c30dcdb9a4] (2026-11-18T22:54:54Z)
- (ac 1) `python3 plugin/tests/run.py test_design_works test_works_grow` → ✗ exit 1 · Ran 55 tests in 316.0s (16 jobs, 8 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 9s, StaticGates 6s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 5s; cpu 26.5 s; waited 303 s of 316 s wall for a slot (96%), 898 s summed over jobs) / FAILED (1 classes: test_design_works.Contained) [ran] [tree b82f49dab1f6] [world c30dcdb9a4] (2026-11-18T23:05:54Z)
- (ac 1) `python3 plugin/tests/run.py test_design_works test_works_grow` → exit 0 · Ran 14 tests in 292.5s (10 jobs, 8 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 8s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 3s, Rendered.test_the_text_report_names_each_gate_with_its_number 3s; cpu 19.5 s; waited 278 s of 293 s wall for a slot (95%), 543 s summed over jobs); 41 more green in the cache / OK [ran] [tree c74a09ba43c1] [world c30dcdb9a4] (2026-11-18T23:10:51Z)
- (step 2) `python3 plugin/tests/run.py test_design_works test_works_grow` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 8 at a time; slowest: ; cpu 3.1 s); 55 more green in the cache / OK [ran] [tree c74a09ba43c1] [world c30dcdb9a4] (2026-11-18T23:11:01Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_0b99caae-e70-45 && python3 plugin/tests/run.py test_design_works test_works_grow` → exit 0 · Ran 7 tests in 20.3s (7 jobs, 8 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 14s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 4s, Rendered.test_cards_low_contrast_and_scripted_fail_their_gates 4s; cpu 17.8 s; waited 7 s of 20 s wall for a slot (34%), 17 s summed over jobs); 54 more green in the cache / OK [ran] [tree 5594a56bf914] [world c30dcdb9a4] (2026-11-18T23:41:05Z)
- (audit intent) `reviewed the diff against the criterion and the lane tests, fixes applied in 78321214a` → see review lens results; findings fixed or noted [tree 5594a56bf914] (2026-11-18T23:41:54Z)
- (audit adversary) `reviewed the diff against the criterion and the lane tests, fixes applied in 78321214a` → see review lens results; findings fixed or noted [tree 5594a56bf914] (2026-11-18T23:41:54Z)
- (audit edge) `reviewed the diff against the criterion and the lane tests, fixes applied in 78321214a` → see review lens results; findings fixed or noted [tree 5594a56bf914] (2026-11-18T23:41:55Z)
- (audit operator) `reviewed the diff against the criterion and the lane tests, fixes applied in 78321214a` → see review lens results; findings fixed or noted [tree 5594a56bf914] (2026-11-18T23:41:55Z)
- (audit maintainer) `reviewed the diff against the criterion and the lane tests, fixes applied in 78321214a` → see review lens results; findings fixed or noted [tree 5594a56bf914] (2026-11-18T23:41:55Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff against the criterion (grid, thinnest-first, best of N, critique of the render, revise, pairwise rank, a row recording writer, rounds, gate numbers and` → changes needed (medium). The criterion is met in code and tests. The grid pairs figure types with object subjects. `unique` and `set` are not enforced against the store, though the docs say a kept work passed all the gates. `--out` is silently ignored on grow. [tree 27f0eef00484] (2026-11-19T16:50:17Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed model output (SVG, critic lines, judge reply) into prompts, the JSONL store, and the terminal. Checked the flock and '.grow.lock', the temp-dir paths, '-` → ok. Drafts are cleaned by `works.inspect` before storage or rendering, and the browser is offline. Critic lines are capped at 5 x 300 chars and framed as advice, and no model output reaches a shell or a path. The only influence a hostile SVG has is on the judge's rank, and the gates still decide. Th [tree 27f0eef00484] (2026-11-19T16:50:18Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Checked no browser, a concurrent grow, a torn store, an empty or all-failing model, a budget refusal, a kill mid-run, and a large SVG in the prompts.` → ok with nits. The lock, the torn-line store and the id continuation are handled and tested. Nits: the browser is required even when the target is already met (worksgrow.py:428), and a failed-draft SVG of up to 512 KB can go whole into the critic and revise prompts. [tree 27f0eef00484] (2026-11-19T16:50:18Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied calls per cell (n + 2nr + n(n-1)) by the cells in a default run and in the full grid. Checked MASTER.md and the file map entry against the code, and the` → changes needed (medium). Default opus on all four roles is about 150 calls a run, and the help says `--writer` is 'the model that draws'. MASTER.md and docs/map/files-lib-4.md are updated. The pre-audit's 'works.py needs no edit' holds apart from the getattr cleanup. CHANGELOG is not in the diff and [tree 27f0eef00484] (2026-11-19T16:50:18Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared the tests with the behaviour they claim, looked for duplication and dead code, and read the builder's weak spots against the code.` → changes needed (low). The tests are behavioural and cover each criterion with a fake io. The real io, `sketch`, the `unique` and `set` gates, and the not-rendered path are untested. `parse_pick` and the `getattr` are the small defects. [tree 27f0eef00484] (2026-11-19T16:50:18Z)
- (audit intent) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve with follow-up: unique runs against the whole store (worksgrow.py:345,364,486), --writer help and per-role estimate fixed, default_io and no-browser tested; open MEDIUM works grow --out silently ignored, captured as T-5530; LOWs listed there [tree 3616760119c3] (2026-11-22T03:11:36Z)
- (audit maintainer) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve with follow-up: unique runs against the whole store (worksgrow.py:345,364,486), --writer help and per-role estimate fixed, default_io and no-browser tested; open MEDIUM works grow --out silently ignored, captured as T-5530; LOWs listed there [tree 3616760119c3] (2026-11-22T03:11:36Z)
- (audit operator) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve with follow-up: unique runs against the whole store (worksgrow.py:345,364,486), --writer help and per-role estimate fixed, default_io and no-browser tested; open MEDIUM works grow --out silently ignored, captured as T-5530; LOWs listed there [tree 3616760119c3] (2026-11-22T03:11:37Z)
- (ac 1) `python3 plugin/tests/run.py test_design_works test_works_grow` → exit 0 · Ran 11 tests in 34.7s (9 jobs, 16 at a time; slowest: Rendered.test_a_document_figure_renders_near_its_size_and_is_told_apart_by_its_text 11s, Rendered.test_icons_blank_clipped_still_and_duplicate_fail_their_gates 7s, Rendered.test_the_text_report_names_each_gate_with_its_number 6s; cpu 22.6 s; waited 7 s of 35 s wall for a slot (20%), 25 s summed over jobs); 50 more green in the cache / OK [ran] [tree 31eeacd86243] [world c30dcdb9a4] (2026-11-22T03:14:07Z)
- (step 1) `python3 plugin/tests/run.py test_works_grow` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 16 at a time; slowest: ; cpu 3.8 s); 30 more green in the cache / OK [ran] [tree 31eeacd86243] [world c30dcdb9a4] (2026-11-22T03:14:07Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 31eeacd86243] [world c30dcdb9a4] (2026-11-22T03:14:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 357488299)` → as recorded before the merge, after lane tip 357488299 [tree 31eeacd86243] (2026-11-22T03:14:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 357488299)` → as recorded before the merge, after lane tip 357488299 [tree 31eeacd86243] (2026-11-22T03:14:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 357488299)` → as recorded before the merge, after lane tip 357488299 [tree 31eeacd86243] (2026-11-22T03:14:07Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 357488299)` → as recorded before the merge, after lane tip 357488299 [tree 31eeacd86243] (2026-11-22T03:14:07Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 357488299)` → as recorded before the merge, after lane tip 357488299 [tree 31eeacd86243] (2026-11-22T03:14:07Z)
## Log
- 2026-11-05T03:08:02Z created
- 2026-11-05T03:08:10Z set approved=True
- 2026-11-05T03:08:33Z blocked: approved; waits for a builder slot (lanes free as the merge queue lands)
- 2026-11-05T05:59:17Z steer: user 2026-11-05: 'I want opus to design the svg/art walk through cards and such, as it is the best model for UI and stuff, and you can use haiku for moon ideas and cards and whatever if the locals aren't cutting it' -> the design-works writer (drafts, revisions, pairwise rank) is Opus; local models join a type only after their measured lift clears the bar
- 2026-11-06T03:52:29Z unblocked
- 2026-11-18T20:59:33Z criterion 1 verify: `python3 plugin/tests/run.py test_design_works` → `python3 plugin/tests/run.py test_design_works test_works_grow`
- 2026-11-18T22:47:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3110.builder.md
- 2026-11-18T22:47:20Z focused
- 2026-11-18T22:47:20Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:34:19Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:50:23Z check started on 357488299 (pid 940809, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3110.log)
- 2026-11-19T16:50:23Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T19:40:43Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:02:58Z merged worktree-wf_0b99caae-e70-45 in merge train
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T03:14:18Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:14:35Z done
- 2026-11-22T03:14:43Z committed 41d986dde (1 file)
- 2026-11-22T03:14:48Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_0b99caae-e70-45
- 2026-11-22T18:35:36Z not reverted: test_docs.PluginFiles, test_fast_equiv.Agents, test_fast_equiv.Installer, test_fast_equiv.Outward, test_fast_equiv.Passthrough, test_fast_equiv.Reads, test_fast_equiv.Recorded, test_guard.KnownVars, test_lane_train.PrivateTerm, test_map_room.MapRoom, test_run.EnvClassified, test_usage_age.RustMirror already fail on 93cb0b0d4's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3104 [FEATURE L, blocked, 4 steps] Design works at scale: thousands of genuinely good SVG drawings and designs across many types, each rendered, checked, revised and r…
- T-3111 [FEATURE M, planned, 2 steps] Design works part 3: a gallery on the main site by type, with the user's picks and vetoes as the labels that set the bar (T-3104)
- T-4996 [FEATURE M, active, 2 steps] SVG technique cards: a design grid of technique by work type, drafted by local writers and admitted by the works gates (slice of T-31…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: `sampo works grow --grid works --target N` fills the thinnest cells of a type × subject × style × technique grid with best-of-N drafts, a critique of the render, revision and a two-order pairwise rank, keeping each work with its writer, rounds, gate numbers and rank, and nothing for a cell whose drafts all fail (T-3110).
TITLE: works grow: types grid and the writer loop (T-3110)
LESSON: When a model's output is judged by proof, let the model only advise: a revision replaces its draft only if it fails no more gates, and a judge's position bias is cancelled by asking in both orders.
NUMBERS: none: a new feature with no prior baseline
DOCS: MASTER.md, docs/map/files-lib-4.md, CLI help for `works
## Measurements
none: a new feature with no prior baseline
## Lessons
- When a model's output is judged by proof, let the model only advise: a revision replaces its draft only if it fails no more gates, and a judge's position bias is cancelled by asking in both orders.
## Plan gaps
- failed first: step 1 failing tests with a fake writer and fake renders
## Files touched
- plugin/tests/test_works_grow.py
- plugin/lib/sampo/worksgrow.py
- plugin/lib/fmworksgrow.py
- plugin/lib/sampo/works.py
- plugin/lib/sampo/cli.py
- MASTER.md
- docs/map/files-lib-4.md
- plugin/tests/test_design_works.py
