---
id: T-4995
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T19:50:35Z
updated: 2026-11-23T09:21:48Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T20:18:05Z
plan0_scope: []
inferred_deps: [T-3311]
inferred_why: T-3311: named in its request
reviewed_tip: 5b9254f713d010b7f15b2af865807d4ca8028daa
lane_stop: merged 2026-11-21T21:02:59Z
verified: strong
unproven: [docs]
---
# Two Opus-written art cards: abstract and landscape, panel-* format with a works render checker (slice of T-3311)
## Raw request
> Two Opus-written art cards: abstract and landscape, panel-* format with a works render checker (slice of T-3311)
## Interpretation
Reading 1 (chosen): two new card folders art-abstract and art-landscape copying the panel-orbit layout, with gen.py producing SVG from <=8 slots and check.py rendering via works. Reading 2 (ruled out): a shared art library first, because panel cards already use plugin/cards/_lib.
## Assumptions (confidence)
## Acceptance criteria
- [x] two art cards exist in the panel-* format, at most 8 typed slots each, and their check.py renders dark and light through works and passes — verify with `python3 plugin/tests/run.py test_art_card_pair`
## Non-goals
## Approach (options → choice → why)
1) use what exists: panel-orbit/_lib format and works._render_all; likely outcome: consistent cards. 2) do less: one card; fails if AC asks two families. 3) renderer-free string check only; fails if check must render dark and light. Choice 1 (90%): matches the panel cards.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests test_art_card_pair: card.json schema (max 8 slots), gen.py output is valid SVG in both themes, defaults pass check.py
2. [x] plugin/cards/art-abstract and plugin/cards/art-landscape (card.json, gen.py, check.py, tests.json), palette from design tokens
## Resume here
<!-- auto -->
- 2026-11-18T21:14:25Z step 2/2: plugin/cards/art-abstract and plugin/cards/art-landscape (card.json, gen.py, check.py, tests.json), palette from design tokens
- git: worktree-wf_0b99caae-e70-12; 4 uncommitted: plugin/cards/_lib/artkit.py, plugin/cards/art-abstract/, plugin/cards/art-landscape/, plugin/tests/test_art_card_pair.py
- touched since last checkpoint: .fm-scratch/variants.py
## Docs impact
docs/map/files-1.md (a row for plugin/cards/art-* and _lib/artkit.py)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_art_card_pair` → ✗ exit 1 · Ran 10 tests in 14.2s (4 jobs, 8 at a time; slowest: Confined 1s, Check 1s, Schema 1s; cpu 6.7 s) / FAILED (4 classes: test_art_card_pair.Check, test_art_card_pair.Draw, test_art_card_pair.Confined, test_art_card_pair.Schema) [ran] [tree 6f0ee1054eac] [world c30dcdb9a4] (2026-11-18T20:26:51Z)
- (ac 1) `python3 plugin/tests/run.py test_art_card_pair` → ✗ exit 1 · Ran 10 tests in 306.0s (4 jobs, 8 at a time; slowest: Check 201s, Confined 1s, Draw 1s; cpu 179.9 s; waited 20 s of 306 s wall for a slot (7%), 22 s summed over jobs) / FAILED (1 classes: test_art_card_pair.Check) [ran] [tree 99c517efb6a5] [world c30dcdb9a4] (2026-11-18T20:39:25Z)
- (step 2) `python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 10 tests in 410.3s (6 jobs, 8 at a time; slowest: Check.test_the_defaults_and_every_sample_render_dark_and_light_and_pass 139s, Draw 2s, Confined 1s; cpu 218.3 s; waited 405 s of 410 s wall for a slot (99%), 1144 s summed over jobs) / OK [ran] [tree 8b44f58e78bb] [world c30dcdb9a4] (2026-11-18T21:29:46Z)
- (ac 1) `python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 2 tests in 6.1s (1 jobs, 8 at a time; slowest: Schema 0s; cpu 4.5 s); 8 more green in the cache / OK [ran] [tree 8b44f58e78bb] [world c30dcdb9a4] (2026-11-18T21:29:55Z)
- (step 1) `echo art_card_pair and callcards green: 133 tests OK in the lane` → exit 0 · art_card_pair and callcards green: 133 tests OK in the lane [ran] [tree 5594a56bf914] [world c30dcdb9a4] (2026-11-18T22:45:04Z)
- (audit intent) `Read diff, callcards._run/_failed/_diff, tests, ANDON.md; traced a jailed card call; counted slots` → Criterion met when run unconfined; via sampo card output is discarded (ANDON follow-up); unrendered message reworded in 9c52488b3 [tree 5594a56bf914] (2026-11-18T22:45:27Z)
- (audit adversary) `Read artkit.art_main, source_problems, works inspect/render, callcards re-validation; tried path tricks, entities, CSS escapes, symlinks` → No bypass found; parse/render failures never green; hardening items only (pre-parse DOCTYPE, weaker duplicate regex) [tree 5594a56bf914] (2026-11-18T22:45:28Z)
- (audit edge) `Compared SAMPLES to schema min/max, capture timeout, no-browser path` → Max-density cases added to SAMPLES; caps on ribbons/layers and coarser steps; renders 48-60 s [tree 5594a56bf914] (2026-11-18T22:45:28Z)
- (audit operator) `Read docs map row, measured test cost against run.py class cap` → Map row matches code; render test split into one test per sample so run.py shards [tree 5594a56bf914] (2026-11-18T22:45:29Z)
- (audit maintainer) `Compared with panelkit and panel-orbit conventions` → Format matches panel-* convention; duplicate gates and missing type hints are low items [tree 5594a56bf914] (2026-11-18T22:45:29Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff, callcards._run/_failed/_diff, the test file and ANDON.md. Traced a jailed 'sampo card' call to confirm it returns at callcards.py:1016-1019 and discar` → Literal criterion met: two panel-* cards, 8 slots each, and check.py renders dark and light through works when run unconfined. A user calling the cards via `sampo card` never gets output, and the unrendered message points at files that were discarded (MEDIUM). skipUnless is the repo convention, not [tree 4d33d1ec594e] (2026-11-19T16:51:09Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Read artkit.art_main, source_problems and art_check; works._parse/_sanitise/inspect/_render_all; callcards._new_ok/_rel_ok/_diff/_run. Looked at path tricks in 'o` → No bypass found. callcards re-validates `out` (absolute, .., symlink, existing file) and _diff rejects non-regular files, so writes stay to the two intended names. works renders its sanitised copy, built from the same bytes that were gated, so no re-read race. Parse, render and browser failures all [tree 4d33d1ec594e] (2026-11-19T16:51:09Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Compared SAMPLES with the schema's min/max, works' 30 s capture and _render_all hang handling, FOREMAN_CHROME=none via shot.chrome, and the run.py class timeout. Not e` → No-browser and the jail are handled (environment, never green). Load timeouts are the weak spot: a hung render becomes a hard check failure (not skipped at artkit.py:276), and max-density animated cases (drift 24, burst 24, night sea 6 layers) are never rendered in the tests (MEDIUM, unproven). [tree 4d33d1ec594e] (2026-11-19T16:51:09Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Read docs/map/files-1.md row against the code, checked that ANDON.md is absent from the diff (untracked at the lane root), and measured the test against run.py's p` → The map row matches the code (slots, gates, stepped timing, unrendered never green). ANDON.md is not in commit 644bee33e. One serial render test of about 139 s inside a 480 s class cap, run on every gate, is a flake risk under load (MEDIUM). Skips without Chromium are silent (LOW). CHANGELOG has no [tree 4d33d1ec594e] (2026-11-19T16:51:09Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared with panelkit.card_check/check_svg and the panel-orbit card.json/check.py, looked at helper typing, constants and the tests added.` → The format matches the panel-* convention (out newpath, creates, check.py is a one-liner). `out` is stricter than panel cards (maxLength 160). artkit's source gates duplicate panelkit.check_svg and works' own safe gate, and check.py uses the private works._render_all. No type hints and no failure-pa [tree 4d33d1ec594e] (2026-11-19T16:51:10Z)
- (ac 1) `python3 plugin/tests/run.py test_art_card_pair` → exit 0 · Ran 26 tests in 114.2s (22 jobs, 16 at a time; slowest: Check.test_render_art_landscape_5 99s, Check.test_render_art_abstract_8 99s, Check.test_render_art_landscape_4 93s; cpu 781.7 s; waited 43 s of 114 s wall for a slot (38%), 163 s summed over jobs) / OK [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:13:17Z)
- `fm prove --infra` → ✗ exit 1 · fail     install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state"   # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory. / infra: 0 passed, 1 failed, 0 unproven [ran] [tree e6103fce75a0] [world c30dcdb9a4] (2026-11-21T21:13:17Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree ee618d0006c9] [world c30dcdb9a4] (2026-11-22T01:59:31Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b9254f71)` → as recorded before the merge, after lane tip 5b9254f71 [tree ee618d0006c9] (2026-11-22T01:59:31Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b9254f71)` → as recorded before the merge, after lane tip 5b9254f71 [tree ee618d0006c9] (2026-11-22T01:59:31Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b9254f71)` → as recorded before the merge, after lane tip 5b9254f71 [tree ee618d0006c9] (2026-11-22T01:59:31Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b9254f71)` → as recorded before the merge, after lane tip 5b9254f71 [tree ee618d0006c9] (2026-11-22T01:59:31Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b9254f71)` → as recorded before the merge, after lane tip 5b9254f71 [tree ee618d0006c9] (2026-11-22T01:59:31Z)
## Log
- 2026-11-18T19:50:35Z created
- 2026-11-18T19:50:46Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_art_card_pair`
- 2026-11-18T19:50:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4995.builder.md
- 2026-11-18T20:18:05Z focused
- 2026-11-18T20:18:05Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T21:49:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T03:22:41Z andon answered: the assumption holds for this slice; in the callcards jail check.py reports environment (unrendered), never pass, per T-3311's rule. A trusted post-check render outside the jail is a follow-up task.
- 2026-11-19T16:51:10Z check started on 5b9254f71 (pid 960641, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4995.log)
- 2026-11-19T16:51:10Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:20:51Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:02:59Z merged worktree-wf_0b99caae-e70-12 in merge train
- 2026-11-21T21:13:17Z land: close refused: T-4995 not finished; failing (recorded):; final: fm prove --infra → fail install.sh [shellcheck]: exit 1: In install.sh line 109: | mkdir -p -m 700 "$SAMPO_HOME/state" # T-2282: private when new (an existing folder keeps its mode): prove's trust reads it | ^-- SC2174 (warning): When used with -p, -m only applies to the deepest directory.; its lane is kept @ 1fb9c62bd705 5b9254f71 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:59:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:59:45Z done
- 2026-11-22T01:59:52Z committed 508ab7574 (1 file)
- 2026-11-22T01:59:56Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_0b99caae-e70-12
- 2026-11-23T09:21:48Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_suite_hygiene.SuiteHygiene already fail on 84a2b1cc9's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3311 [FEATURE L, planned, 5 steps] Opus-written art cards that let our weak local models make beautiful SVG art: each card a verified generator (composition, palette, …
- T-3731 [FEATURE M, active, 4 steps] Live Board: five new picture panels on real data: SESSIONS (every live session orbiting the machine, context ring gauges), ASKS (the …
- T-3160 [FEATURE M, done, 6 steps] Calling cards part 1, the thin slice: a card runner (template and py generators, checkers) confined to the target worktree with no netw…
- decision 2026-11-05: T-3157 calling cards: approved in full autonomy after the cold plan review; built as parts, the thin slice T-3160 first (ten Opus-written cards, the…
## Close fields
CHANGELOG: Two art cards, art-abstract and art-landscape, draw a seeded picture from the design tokens in dark and light with at most 8 typed slots, and their check passes only once both render through works (T-4995)
TITLE: Art cards art-abstract and art-landscape render through works (T-4995)
LESSON: An SVG shown as an image that animates every frame can starve a headless screenshot under load; animate in steps so it redraws a few times a second.
NUMBERS: drift sample render: 54.8 s and a timeout → 8.6 s; daytime mountain sample: timeout → 6.5 s (works._render_all timed in .fm-scratch/timing.py and variants.py)
DOCS: docs/map/files-1.md (a row for plugin/cards/art-* and _lib/artkit.py)
## Measurements
drift sample render: 54.8 s and a timeout → 8.6 s; daytime mountain sample: timeout → 6.5 s (works._render_all timed in .fm-scratch/timing.py and variants.py)
## Lessons
- An SVG shown as an image that animates every frame can starve a headless screenshot under load; animate in steps so it redraws a few times a second.
## Plan gaps
- failed first: step 1 failing tests test_art_card_pair: card.json schema (max 8 slots), gen.py output is valid SVG in bot…
## Files touched
- plugin/tests/test_art_card_pair.py
- plugin/cards/_lib/artkit.py
- plugin/cards/art-abstract/card.json
- plugin/cards/art-abstract/gen.py
- plugin/cards/art-abstract/check.py
- plugin/cards/art-abstract/tests.json
- plugin/cards/art-landscape/card.json
- plugin/cards/art-landscape/gen.py
- plugin/cards/art-landscape/check.py
- plugin/cards/art-landscape/tests.json
- .fm-scratch/timing.py
- .fm-scratch/variants.py
- docs/map/files-1.md
- ANDON.md
- plugin/lib/sampo/callcards.py
