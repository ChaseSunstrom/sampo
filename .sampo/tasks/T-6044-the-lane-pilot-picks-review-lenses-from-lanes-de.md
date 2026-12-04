---
id: T-6044
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:36:33Z
updated: 2026-11-23T02:55:35Z
asked: verbatim
builder_model: sonnet
base: 3b2c057f65a0da26479e9f848fea0bcee6d9718b
base_tree: f26e4da9119005d2a596727dfd66dbb98b07e8c2
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T02:18:26Z
plan0_scope: []
builder_returned: 2026-11-23T02:35:17Z
pilot_for: 2026-11-23T02:35:17Z
reviewed_tip: dc4800f1f6575ec596b01467fcb68c6cc2cfcf7c
ptier: normal
ptier_why: claimed M; 5 files; 635 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py
accepted_tip: dc4800f1f6575ec596b01467fcb68c6cc2cfcf7c
accepted_at: 1795401379.5
review_tree: cac1dbb5f8b9
pilot_done_for: 2026-11-23T02:35:17Z
pilot_done_tip: dc4800f1f6575ec596b01467fcb68c6cc2cfcf7c
pilot_outcome: accepted
lane_stop: merged 2026-11-23T02:53:34Z
verified: strong
unproven: [docs, perf-typed]
---
# The lane pilot picks review lenses from lanes.DEPTH_LENSES by tier and touched paths…
## Raw request
> PERF: The lane pilot picks review lenses from lanes.DEPTH_LENSES by tier and touched paths (lenses_for ignores it today) and caches each verdict by diff hash + lens + prompt version, so an unchanged re-review costs no reviewer
> CONTEXT: re-architecture brainstorm T-6036 (research brainstorm-2026-11-22-rearch); baseline per landed lane: lead 465k, builder 778k, reviewer 293k tokens; 1.64 review rounds; lead 4,686 turns/24 h at 180k cache read
> CONTEXT: every feature works in Claude Code and in headless/local-model runs; safety guards never weakened
> DONE-WHEN: an S lane touching no sensitive path runs the depth map's lenses, not all five; a second review of the same diff, lens and prompt version is served from the cache with zero model calls
## Interpretation
lanepilot.lenses_for hard-codes S -> self (haiku, +adversary on sonnet when sensitive) and every other tier -> all five lenses on sonnet, while lanes.review_depth (T-5841) already computes the depth map with its floors (protected path or SECURITY task -> all five, a file a past finding named -> at least normal, SAMPO_REVIEW_DEPTH=full). Reading 1 (chosen): the pilot takes its lenses and model from review_depth, keeps the sensitive floor (adds adversary on sonnet), caches each parsed verdict by sha256(diff) + lens + model + prompt version + sha256(brief), and after a fix round re-reviews only the lenses that asked for changes on the whole new diff while lenses that said ok read only the fix delta (old tip..new tip). Reading 2: cache only; ruled out, the depth map is the larger saving and the steer (T-5707 round 2) asks for the fix-round cut.
## Assumptions (confidence)
## Acceptance criteria
- [x] the pilot's lenses and model come from lanes.review_depth: a trivial/small lane touching no protected or sensitive path runs intent + adversary on haiku, a protected path or SECURITY task runs all five on sonnet, a sensitive diff always includes adversary on sonnet, SAMPO_REVIEW_DEPTH=full gives all five; what core.required_audits asks is still covered — verify with `python3 plugin/tests/run.py test_lanepilot -k LensDepth`
- [x] a second review of the same diff, lens, model, brief and prompt version is served from the cache with zero child launches; a changed diff byte, brief, prompt version or model misses; unparsed, failed or timed-out lenses are never cached; the cache is bounded — verify with `python3 plugin/tests/run.py test_lanepilot -k VerdictCache`
- [x] after a fix round the lenses that asked for changes re-read the whole new diff and the lenses that said ok read only the fix delta, each recorded per lens in the pilot log — verify with `python3 plugin/tests/run.py test_lanepilot -k FixRoundLenses`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: lanes.review_depth for (lenses, model), auditrun's prompt and REPLY_SCHEMA hashed as the prompt version, a JSON-lines cache under the project's state dir with a size cap, train._lane_tip for the tips. Never cache an unparsed, failed or timed-out lens; the key includes the brief hash so a changed criterion misses; core.required_audits stays covered (its pinning test). fails if: a cached ok passes a different change: the key is the full diff bytes, so any byte changes it. 2) Cache keyed by tip sha. fails if: a rebase with the same diff misses and a force-push to the same sha is impossible anyway; the diff hash is strictly better. 3) Do less: depth map only. fails if: the re-review rounds stay at 5x. Choice 1 (80%). Security: adversary review (a cache that serves verdicts is a bypass surface).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: LensDepth, VerdictCache, FixRoundLenses red on trunk (stub child launcher counting calls; no real claude)
2. [x] lenses_for -> review_depth with the sensitive floor; verdict cache (key, bounded store, never caching failures); fix-round lens selection with the delta diff; docs/map line
## Resume here
<!-- auto -->
- 2026-11-23T02:34:26Z step 1/2: test-first: LensDepth, VerdictCache, FixRoundLenses red on trunk (stub child launcher counting calls; no real claude)
- git: worktree-agent-a0987c932060b2d8b; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, docs/map/files-lib-1.md, docs/map/ops-1.md
## Docs impact
docs/map/ops-1.md, docs/map/files-lib-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k LensDepth` → ✗ exit 1 · Ran 9 tests in 6.0s (1 jobs, 16 at a time; slowest: LensDepth 4s; cpu 3.8 s) / FAILED (1 classes: test_lanepilot.LensDepth) [ran] [tree ddc2c280f1f0] [world c30dcdb9a4] (2026-11-23T02:28:02Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 82 tests in 51.7s (55 jobs, 16 at a time; slowest: FixRoundLenses 6s, DryAndAll 4s, VerbRun 4s; cpu 75.7 s; waited 20 s of 52 s wall for a slot (39%), 209 s summed over jobs); 82 more green in the cache / OK [ran] [tree cac1dbb5f8b9] [world c30dcdb9a4] (2026-11-23T02:34:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LensDepth` → exit 0 · Ran 9 tests in 1.9s (9 jobs, 16 at a time; slowest: LensDepth.test_every_group_the_close_gate_asks_is_covered 1s, LensDepth.test_the_dry_plan_and_the_run_name_the_same_lenses_and_model 1s, LensDepth.test_a_sensitive_diff_always_includes_the_adversary_on_sonnet 1s; cpu 5.7 s) / OK [ran] [tree cac1dbb5f8b9] [world c30dcdb9a4] (2026-11-23T02:34:09Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k VerdictCache` → exit 0 · Ran 13 tests in 2.2s (13 jobs, 16 at a time; slowest: VerdictCache.test_the_store_is_bounded 1s, VerdictCache.test_a_changed_model_misses 1s, VerdictCache.test_a_changed_prompt_version_misses 1s; cpu 10.1 s) / OK [ran] [tree cac1dbb5f8b9] [world c30dcdb9a4] (2026-11-23T02:34:12Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k FixRoundLenses` → exit 0 · Ran 4 tests in 1.8s (4 jobs, 16 at a time; slowest: FixRoundLenses.test_the_lens_that_asked_for_changes_reads_the_whole_diff_and_the_clean_ones_only_the_fix 1s, FixRoundLenses.test_a_rewritten_history_reads_the_whole_diff 1s, FixRoundLenses.test_a_sensitive_fix_reads_the_whole_diff 1s; cpu 3.7 s) / OK [ran] [tree cac1dbb5f8b9] [world c30dcdb9a4] (2026-11-23T02:34:14Z)
- (audit adversary) `lead read lanepilot cache_key/_prompt_version/_brief_hash and the hit path: can a cached ok pass a different change?` → no: key = sha256(diff bytes)+lens+model+prompt version+brief hash; only parsed verdicts stored; store 0600 under the project lock in Sampo state (builders can't write it); diff past 64 MiB never cached; stored only if the lane state is unchanged after the review [tree cac1dbb5f8b9] (2026-11-23T02:35:36Z)
- (audit intent) `builder report vs 3 criteria` → LensDepth 9, VerdictCache 13, FixRoundLenses 4 OK; test_lanepilot 82 OK [tree cac1dbb5f8b9] (2026-11-23T02:35:36Z)
- (audit edge) `trunk moves under an identical lane diff; clean lenses reading only the fix delta` → same diff bytes reuse the verdict (context drift accepted, captured); fix-delta read is the planned trade [tree cac1dbb5f8b9] (2026-11-23T02:35:36Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree cac1dbb5f8b9] (2026-11-23T02:36:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree cac1dbb5f8b9] (2026-11-23T02:36:17Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cac1dbb5f8b9] (2026-11-23T02:36:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cac1dbb5f8b9] (2026-11-23T02:36:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cac1dbb5f8b9] (2026-11-23T02:36:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LensDepth` → exit 0 · Ran 9 tests in 2.9s (9 jobs, 16 at a time; slowest: LensDepth.test_every_group_the_close_gate_asks_is_covered 2s, LensDepth.test_the_dry_plan_and_the_run_name_the_same_lenses_and_model 2s, LensDepth.test_a_small_lane_with_no_protected_or_sensitive_path_runs_intent_and_adversary_on_haiku 1s; cpu 6.8 s) / OK [ran] [tree 22703dcd3afb] [world c30dcdb9a4] (2026-11-23T02:55:07Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k VerdictCache` → exit 0 · Ran 13 tests in 5.0s (13 jobs, 16 at a time; slowest: VerdictCache.test_the_store_is_bounded 2s, VerdictCache.test_a_changed_prompt_version_misses 2s, VerdictCache.test_a_changed_diff_byte_misses 2s; cpu 11.4 s) / OK [ran] [tree 22703dcd3afb] [world c30dcdb9a4] (2026-11-23T02:55:07Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k FixRoundLenses` → exit 0 · Ran 4 tests in 3.1s (4 jobs, 16 at a time; slowest: FixRoundLenses.test_the_lens_that_asked_for_changes_reads_the_whole_diff_and_the_clean_ones_only_the_fix 2s, FixRoundLenses.test_a_rewritten_history_reads_the_whole_diff 2s, FixRoundLenses.test_a_sensitive_fix_reads_the_whole_diff 2s; cpu 5.2 s) / OK [ran] [tree 22703dcd3afb] [world c30dcdb9a4] (2026-11-23T02:55:07Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc4800f1f)` → as recorded before the merge, after lane tip dc4800f1f [tree 22703dcd3afb] (2026-11-23T02:55:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc4800f1f)` → as recorded before the merge, after lane tip dc4800f1f [tree 22703dcd3afb] (2026-11-23T02:55:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc4800f1f)` → as recorded before the merge, after lane tip dc4800f1f [tree 22703dcd3afb] (2026-11-23T02:55:07Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc4800f1f)` → as recorded before the merge, after lane tip dc4800f1f [tree 22703dcd3afb] (2026-11-23T02:55:07Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dc4800f1f)` → as recorded before the merge, after lane tip dc4800f1f [tree 22703dcd3afb] (2026-11-23T02:55:07Z)
## Log
- 2026-11-23T00:36:33Z created
- 2026-11-23T01:09:36Z steer: T-5707 round 2 intent finding: after a fix for a finding on one lens, the pilot re-runs all 5 lenses (about 5x the re-review cost); the lens map here should re-review only the lenses that asked for changes plus any whose files the fix touched
- 2026-11-23T02:18:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6044.builder.md
- 2026-11-23T02:18:26Z focused
- 2026-11-23T02:18:26Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T02:35:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T02:53:34Z merged worktree-agent-a0987c932060b2d8b in merge train
- 2026-11-23T02:55:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T02:55:22Z done
- 2026-11-23T02:55:22Z land: close commit pending
- 2026-11-23T02:55:33Z committed 0e3a5aa58 (1 file)
- 2026-11-23T02:55:35Z land: close committed
- 2026-11-23T02:55:35Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0987c932060b2d8b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6045 [PERFORMANCE L, planned, 3 steps] One reviewer child returns every lens in one structured reply over one cached diff (an…
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- research brainstorm-2026-11-22-rearch: Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and s…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: The lane pilot takes its review lenses and model from the depth map, keeps each parsed verdict by diff, lens, model, prompt version and brief so an unchanged re-review launches nothing, and after a fix round lets clean lenses read only the fix (T-6044).
TITLE: Lane pilot reviews by depth map, caches verdicts, reads only the fix for clean lenses (T-6044)
LESSON: A review cache is keyed on every input that changes the answer (diff bytes, lens, model, prompt text, task brief) and stores only parsed verdicts, so a miss is always safe and a hit never stale.
NUMBERS: none: no timing measured; an unchanged re-review launches 0 children (was one per lens), light lanes review with 2 lenses on haiku (was self on haiku, or 5 lenses on sonnet for M)
DOCS: docs/map/ops-1.md, docs/map/files-lib-1.md
LENSES: cost: 2 extra bytes-mode git diffs per pilot plus one cache file read and write per review, zero launches on a hit; error: fails closed (an unreadable diff gives all five lenses on sonnet and no caching, an invalid entry is a miss); races: the cache is stored only if `_state` is unchanged after the review, and the store is written under the project lock; test: `VerdictCache.test_the_same_review_again_launches_no_child` and `FixRoundLenses.test_the_lens_that_asked_for_changes_reads_the_whole_diff_and_the_clean_ones_only_the_fix`; input: diff and findings text are hashed or redacted and capped, the delta base must be 40-hex.
## Measurements
none: no timing measured; an unchanged re-review launches 0 children (was one per lens), light lanes review with 2 lenses on haiku (was self on haiku, or 5 lenses on sonnet for M)
## Lessons
- A review cache is keyed on every input that changes the answer (diff bytes, lens, model, prompt text, task brief) and stores only parsed verdicts, so a miss is always safe and a hit never stale.
## Plan gaps
- failed first: step 1 test-first: LensDepth, VerdictCache, FixRoundLenses red on trunk (stub child launcher counting call…
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanepilot.py
- docs/map/files-lib-1.md
- docs/map/ops-1.md
