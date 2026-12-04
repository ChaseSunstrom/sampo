---
id: T-3051
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py]
depends_on: []
source: user
created: 2026-11-05T00:18:06Z
updated: 2026-11-22T16:05:34Z
inferred_deps: [T-3050]
inferred_why: T-3050: named in its request
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T19:50:38Z
plan0_scope: [plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py]
reviewed_tip: 49df171dae7041c11402666eecae567a1ff856af
lane_stop: refused 2026-11-22T16:05:34Z
verified: strong
unproven: [docs]
postmerge_red: test_lane_train.PrivateTerm
postmerge_sha: 4b6ce99dd24ff6773f4970b94b6f2e49fa285665
postmerge_at: 2026-11-22T16:05:34Z
---
# Moons learn from misses: every feature the user asks for that no moon predicted…
## Raw request
> Moons learn from misses: every feature the user asks for that no moon predicted (T-3050's Kalevala, an orchestrator of towers; T-3034's network view; T-3044's progress view) becomes a blind-spot question in the generator's prompt and a Sampo-grid cell, and a miss count is tracked per generation (the user: 'how come ideas like that were never come up with during the moons? for features/capabilities?'). Root causes found: the generator prompt says payoffs never land 'on the harness's own parts', the write rule rejects payoffs naming tower/generation/harness/sampo, the grid has no Sampo-architecture cells, and the one-day kill judge killed 70 of 127 orchestration-like moons as 'needs a tool nobody has built'
## Interpretation
Reading 1 (taken): moons learn from their misses: every feature the user asks for that no moon predicted becomes data for the generator: a blind-spot question in the prompts of the cells it belongs to, a new Sampo-grid cell when it names an area the grid lacks, and a miss count per generation (moons that predicted a later user ask / user asks no moon predicted). Reading 2 (ruled out): a hand-written list of the missed ideas added to the prompt: the user's rule is to learn gaps from data, never hardcoded lists.
## Assumptions (confidence)
## Acceptance criteria
- [x] Every user feature ask since the moons began is matched against the kept moons; asks no moon predicted are listed as misses with the nearest moon and its similarity — verify with `python3 plugin/tests/run.py test_moons_scale`
- [x] Each miss becomes a blind-spot question in the prompts of the cells it belongs to, and a new Sampo-grid area when its subject has none — verify with `python3 plugin/tests/run.py test_moons_scale`
- [x] A miss rate per generation (asks predicted by a kept moon / all asks) is shown in sampo genesis moonshot --status and recorded each generation — verify with `python3 plugin/tests/run.py test_moons_scale`
- [x] The known misses are caught: T-3050's Kalevala (an orchestrator of towers), T-3034's network view and T-3044's progress view each show as a miss with its nearest moon, or as predicted with the moon that predicted it — verify with `python3 plugin/tests/run.py test_moons_scale`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the user's FEATURE requests are in the ledger (source user, type FEATURE); match each against the kept moons with the embed or shingle similarity moonscale already has; an ask with no kept moon above BAR['novel'] is a miss; misses feed _hints per cell and, through their nouns, new Sampo-grid areas: likely outcome: the generator sees what it missed, measured each generation. 2) the brainstorm's blind-spots lens alone: fails if: moons never read it. 3) a model judge deciding misses: fails if: costly and unverifiable; similarity first, a judge only for borderline pairs. 4) do less: count misses only: fails if: nothing changes the generator. Choice 1 (80%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/rune.py, docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py; past FIXes T-3220.
## Execution prompt
## Steps
1. [x] match asks to kept moons, list misses (tests first)
2. [x] misses into prompts and grid areas (tests first)
3. [x] the miss rate per generation (tests first)
## Resume here
<!-- auto -->
- 2026-11-18T19:56:41Z step 1/3: match asks to kept moons, list misses (tests first)
- git: worktree-wf_44b1bc10-aac-9; 1 uncommitted: plugin/tests/test_moons_scale.py
- touched since last checkpoint: plugin/tests/test_moons_scale.py
## Docs impact
docs/map/files-lib-3.md (a T-3051 line under fmmoonscale).
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:11:12Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:11:12Z)
- (ac 3) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:11:12Z)
- (ac 4) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:11:12Z)
- (step 1) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 31 s [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:11:12Z)
- (step 1) `python3 plugin/tests/run.py test_moons_scale -k Misses` → exit 0 · Ran 11 tests in 4.9s (1 jobs, 8 at a time; slowest: Misses 1s; cpu 1.6 s) / OK [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:12:44Z)
- (step 2) `python3 plugin/tests/run.py test_moons_scale -k Misses` → exit 0 · Ran 11 tests in 2.2s (1 jobs, 8 at a time; slowest: Misses 1s; cpu 1.4 s) / OK [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:12:55Z)
- (step 3) `python3 plugin/tests/run.py test_moons_scale -k Misses` → exit 0 · Ran 11 tests in 1.5s (1 jobs, 8 at a time; slowest: Misses 1s; cpu 1.2 s) / OK [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:12:57Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 13 tests in 13.2s (4 jobs, 8 at a time; slowest: Cli 1s, YieldRouting 1s, Admit 0s; cpu 8.2 s); 140 more green in the cache / OK [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:13:14Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 20 tests in 18.3s (4 jobs, 8 at a time; slowest: Route 2s, Wilder 1s, Pace 1s; cpu 9.0 s); 133 more green in the cache / OK [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:13:36Z)
- (ac 3) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 13 tests in 14.2s (2 jobs, 8 at a time; slowest: Catalogue 2s, Embed 1s; cpu 8.4 s); 140 more green in the cache / OK [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:13:52Z)
- (ac 4) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 13 tests in 11.8s (2 jobs, 8 at a time; slowest: Catalogue 1s, Embed 0s; cpu 7.9 s); 140 more green in the cache / OK [ran] [tree 74d54ae8b6b3] [world c30dcdb9a4] (2026-11-18T20:14:05Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-9 && python3 plugin/tests/run.py test_moons_scale -k Misses` → exit 0 · Ran 14 tests in 6.0s (1 jobs, 8 at a time; slowest: Misses 2s; cpu 1.6 s) / OK [ran] [tree 605c121e6108] [world c30dcdb9a4] (2026-11-18T21:06:00Z)
- (step 3) `cd ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-9 && python3 plugin/tests/run.py test_genesis -k genesis_seed_records` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 8 at a time; slowest: GenesisDrift 1s; cpu 1.3 s) / OK [ran] [tree 605c121e6108] [world c30dcdb9a4] (2026-11-18T21:06:06Z)
- (audit intent) `Read diff, T-3051 block in moonscale.py, rune.py wiring, Misses tests; traced each criterion` → Asks matched to nearest moon with similarity, blind-spot prompts and new areas (newest-first cap fixed), rate in --status, rate recorded per generation by genesis seed (now tested) [tree 605c121e6108] (2026-11-18T21:17:02Z)
- (audit adversary) `Traced ask and moon text into prompts (_norm redact, c.fit, _safe), sha1 digest, writes under moons/, exception paths` → Prompt defence matches existing hints; write_atomic safe for parallel refresh; LockTimeout gap fixed via best_effort; sha1 only a cache key [tree 605c121e6108] (2026-11-18T21:17:02Z)
- (audit edge) `Read _reps, _embedder, misses, refresh_misses, _stored, timestamp compare, shingle bounds` → Shingle bar unreachable fixed with containment; digest includes embedder availability; corrupt/empty files handled; late rule sound [tree 605c121e6108] (2026-11-18T21:17:03Z)
- (audit operator) `Costed embeds per refresh, digest cache, prompt growth, docs and CHANGELOG` → Embeds once per kept-set change, prompt growth bounded (2 hints per area, 8 areas); CHANGELOG line added; --status can embed and write (noted) [tree 605c121e6108] (2026-11-18T21:17:03Z)
- (audit maintainer) `Compared helpers with existing ones, checked a test per behaviour` → Reuses _at,_reps,_nearest,_bar,_norm; added tests for seed wiring, newest-ask cap, shingle prediction, LockTimeout [tree 605c121e6108] (2026-11-18T21:17:04Z)
- (audit intent) `fm-reviewer 2026-11-19: I read each finding against the fix diff and the tests, then traced the new code paths in the lane's moonscale.py and rune.py, including the grow and seed callers that still refresh the misses.` → Both MEDIUMs are truly fixed and each new test would fail on the old code: the shingle bar now needs MISS_RARE=6 rare 5-grams and the rate is marked approximate, and --status reads the stored result only. The 2 LOWs (embed retry back-off, misses verb guard) are fixed. The learned-area churn LOW is l [tree c8f352db5885] (2026-11-19T15:31:49Z)
- (audit edge) `fm-reviewer 2026-11-19: I walked the rare-gram filter with 1 to 10,000 kept moons, a down embed server across two digests, a corrupt misses.json, and an empty or absent stored result in the verb.` → The logic holds. Small stores (3 moons or fewer) are never filtered. The 60 s back-off only applies to the same digest. The only gaps are small: a non-numeric retry_at raises TypeError that best_effort does not catch, and the 'late' flag ignores MISS_RARE. [tree c8f352db5885] (2026-11-19T15:31:49Z)
- (audit adversary) `fm-reviewer 2026-11-19: I checked whether the new fields or paths let untrusted text reach a model, a shell or a secret store, or bypass a guard.` → No new exposure. No new network, shell or guard path was added, and ask text still reaches prompts only through the existing _safe and c.fit in blind_spots. A planted misses.json can only trigger the TypeError nit above. [tree c8f352db5885] (2026-11-19T15:31:49Z)
- (audit operator) `fm-reviewer 2026-11-19: I multiplied out cost: --status goes from a full brief and archive load plus up to 10,000 embeds to one small file read. A refresh now loads the briefs once, and a down embedder is retried at most once per 60 s per diges` → Cost per call fell sharply. The only added work is _rare, one pass over all kept moons' shingles (about 7M set operations at 10k moons, a few seconds), and it runs only in the shingle fallback, once per digest or back-off window. A 120 s embed hang, if the server accepts connections but never answer [tree c8f352db5885] (2026-11-19T15:31:49Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the brief's four criteria against the diff and the Misses and genesis seed tests, and grepped the lane's moonscale.py and tests for the` → All four criteria are implemented and tested (asks, misses with nearest moon and similarity, blind spots plus learned areas, rate in --status and per generation). The merge kept both sides: base_areas holds trunk's kalevala.FIXED body and sampo_areas is the lane's wrapper. No SAMPO_AREAS remains in [tree 8bc602ab9cf0] (2026-11-19T16:52:34Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed the user's ask text into the generator prompt and the embedder profile choice.` → Only the title goes into the prompt, passed through _safe and c.fit and labelled as data. Sensitive projects keep the loopback-only embedder, and no shell, guard or secret path is touched. [tree 8bc602ab9cf0] (2026-11-19T16:52:35Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced misses, refresh_misses, _reps, _area_of and the shingle containment path with empty, large and failing inputs.` → Empty asks, empty kept set, a corrupt misses.json and a lock timeout are handled. The 0.15 shingle containment bar is untested against real long moons. A down embedder defeats the digest cache. The area cap evicts older learned areas. [tree 8bc602ab9cf0] (2026-11-19T16:52:35Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Costed each added call site: every _grow, every 'genesis moonshot --status', every 'genesis seed'.` → The digest cache means an unchanged set costs one brief load plus a hash. A changed set costs a second load of all briefs and an embed of every ask, plus a first-time embed of every uncached kept moon (up to the 10,000 target) inside a status call. Prompt growth is bounded at 2 hints per area and 8 [tree 8bc602ab9cf0] (2026-11-19T16:52:35Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared the new helpers with existing ones and checked each behaviour for a test that fails without it.` → changes needed. Reuses _at, _reps, _nearest, _bar and _norm, so little is duplicated. The _kept helper partly overlaps the pool and survivors logic (minor). Tests assert behaviour through the fake embedder. Gaps: no test for the seed wiring, the cap preferring the newest ask, shingle prediction, cor [tree 8bc602ab9cf0] (2026-11-19T16:52:36Z)
- (audit maintainer) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: seed wiring, newest-ask cap, bounded grid and shingle prediction now tested (test_moons_scale.py:2483-2545); open LOW: _kept overlaps pool logic, no defect [tree 3616760119c3] (2026-11-22T03:11:35Z)
- `python3 plugin/tests/run.py test_moons_scale` → ✗ exit 1 · Ran 162 tests in 21.1s (35 jobs, 16 at a time; slowest: Embed 0s, Promote 0s, LowPool 0s; cpu 13.7 s) / FAILED (35 classes: test_moons_scale.ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start, test_moons_scale.GrowHeld, test_moons_scale.Misses, test_moons_scale.KeepGrow, test_moons_scale.Writers, +30 more) (start tree + this task's tests) [ran] [tree 6fa8d65eafb8] [world c30dcdb9a4] (2026-11-22T03:45:52Z)
- `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 150 tests in 20.1s (28 jobs, 16 at a time; slowest: ParallelEndpoints 6s, GrowHeld 3s, Misses 2s; cpu 22.6 s; waited 6 s of 20 s wall for a slot (32%), 47 s summed over jobs); joined 1 (12 tests green in a run beside this one) / OK [ran] [tree 6fa8d65eafb8] [world c30dcdb9a4] (2026-11-22T03:45:52Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 162 tests in 24.3s (35 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, KeepGrow 3s, GrowHeld 3s; cpu 28.2 s; waited 11 s of 24 s wall for a slot (46%), 92 s summed over jobs) / OK [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:50Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 162 tests in 24.3s (35 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, KeepGrow 3s, GrowHeld 3s; cpu 28.2 s; waited 11 s of 24 s wall for a slot (46%), 92 s summed over jobs) / OK [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:50Z)
- (ac 3) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 162 tests in 24.3s (35 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, KeepGrow 3s, GrowHeld 3s; cpu 28.2 s; waited 11 s of 24 s wall for a slot (46%), 92 s summed over jobs) / OK [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:50Z)
- (ac 4) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 162 tests in 24.3s (35 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, KeepGrow 3s, GrowHeld 3s; cpu 28.2 s; waited 11 s of 24 s wall for a slot (46%), 92 s summed over jobs) / OK [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:50Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 7f18b1f144a7] [world c30dcdb9a4] (2026-11-22T03:49:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49df171da)` → as recorded before the merge, after lane tip 49df171da [tree 7f18b1f144a7] (2026-11-22T03:49:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49df171da)` → as recorded before the merge, after lane tip 49df171da [tree 7f18b1f144a7] (2026-11-22T03:49:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49df171da)` → as recorded before the merge, after lane tip 49df171da [tree 7f18b1f144a7] (2026-11-22T03:49:50Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49df171da)` → as recorded before the merge, after lane tip 49df171da [tree 7f18b1f144a7] (2026-11-22T03:49:50Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 49df171da)` → as recorded before the merge, after lane tip 49df171da [tree 7f18b1f144a7] (2026-11-22T03:49:50Z)
- (audit adversary) `fm-reviewer (Sonnet) read each merge's net change on trunk foreman/build on 2026-11-21 (read-only; no test runs), lenses as named per task` → approve: hashlib.sha1 (moonscale.py:2255) is only a change-detection key for moons/misses.json; no trust decision depends on it [tree 7f18b1f144a7] (2026-11-22T03:50:40Z)
## Log
- 2026-11-05T00:18:06Z created
- 2026-11-05T00:39:38Z set depends_on=['T-3045'], scope=['plugin/lib/sampo/moonscale.py', 'plugin/tests/test_moons_scale.py']
- 2026-11-05T00:39:40Z planned: it has criteria and steps
- 2026-11-05T00:39:40Z set approved=True
- 2026-11-05T02:03:02Z set depends_on=[]
- 2026-11-05T02:03:12Z blocked: planned and briefable; waits for a builder slot (6 of 6 out: T-3055, T-3083, T-3093 and the cli guards' one branch counted as T-3087, T-3088, T-3089) until the merge chain lands them
- 2026-11-06T03:52:37Z unblocked
- 2026-11-18T19:50:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3051.builder.md
- 2026-11-18T19:50:38Z focused
- 2026-11-18T19:50:38Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T20:49:47Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T21:17:04Z scope: rune.py wires the genesis seed and --status, CHANGELOG.md and docs/map are the required docs, test_guard_exec_vectors.py is an unrelated edit in the main checkout not in the lane
- 2026-11-19T15:31:48Z review nit (LOW) wf_44b1bc10-aac-9/plugin/lib/sampo/moonscale.py:2256: `now < old.get("retry_at", 0)` raises TypeError if misses.json holds a non-numeric retry_at (hand-edited or corrupt). best_effort and misses_or_stored do not catch TypeError, so the misses verb and grow's best_effort call would fail, although _stored is written to tolerate bad files. Fix: Guard with `type(old.get("retry_at")) in (int, float) and now < old["retry_at"]`.
- 2026-11-19T15:31:48Z review nit (LOW) wf_44b1bc10-aac-9/plugin/lib/sampo/moonscale.py:2221: The 'late' flag still uses the bare containment bar and skips the new MISS_RARE gate. In shingle mode a miss that failed only on rare-gram count can read 'written after the ask' (the moons learned it) when no real match exists. Fix: Apply the same `len(rep[x['id']] & rep[i]) >= MISS_RARE` condition (or factor out a helper `_near(method, rep, x, i, s)` used at both lines).
- 2026-11-19T15:31:48Z review nit (LOW) wf_44b1bc10-aac-9/plugin/lib/sampo/rune.py:4538: When the refresh fails and misses_or_stored falls back to _stored, the verb prints the old result with no sign that it is stale. The test covers misses_or_stored, not the CLI verb. Fix: Have the verb add a 'stored result (refresh busy)' line or key when best_effort returned None, and add a CLI-level test.
- 2026-11-19T15:31:49Z review nit (LOW) wf_44b1bc10-aac-9/plugin/lib/sampo/rune.py:4593: The --status JSON copies only asks, rate and method from the stored result, so the new 'approximate' flag shows in the text line but is missing from the JSON consumers read. A rate from the shingle fallback looks exact there. Fix: Add "approximate" to the key tuple.
- 2026-11-19T16:52:38Z check started on 49df171da (pid 1002785, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3051.log)
- 2026-11-19T16:52:38Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T21:52:03Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:02:58Z merged worktree-wf_44b1bc10-aac-9 in merge train
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T03:12:54Z land: close refused: T-3051 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/rune.py is listed in .fmproved: no red→green proof: sampo task prove T-3051 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3051 --run "<test cmd>", both times), or say why there is none (sampo task set T-3051 --section "… @ 31c95c522729 49df171da a32e977863e6
- 2026-11-22T03:20:07Z land: close refused: T-3051 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/rune.py is listed in .fmproved: no red→green proof: sampo task prove T-3051 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3051 --run "<test cmd>", both times), or say why there is none (sampo task set T-3051 --section "… @ 31c95c522729 49df171da d4a88b1f9ff1
- 2026-11-22T03:26:50Z land: close refused: T-3051 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/rune.py is listed in .fmproved: no red→green proof: sampo task prove T-3051 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3051 --run "<test cmd>", both times), or say why there is none (sampo task set T-3051 --section "… @ 31c95c522729 49df171da d8c805e8eafd
- 2026-11-22T03:36:07Z land: close refused: T-3051 not finished, nothing ran: 1 thing missing; plugin/lib/sampo/rune.py is listed in .fmproved: no red→green proof: sampo task prove T-3051 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3051 --run "<test cmd>", both times), or say why there is none (sampo task set T-3051 --section "… @ 31c95c522729 49df171da 7cda9e40ea18
- 2026-11-22T03:49:57Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:50:06Z done
- 2026-11-22T03:50:18Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_44b1bc10-aac-9
- 2026-11-22T15:56:05Z not reverted for test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_run.EnvClassified: already fail on 4b6ce99dd's first parent (trunk-red)
- 2026-11-22T16:05:34Z red after merge: test_lane_train.PrivateTerm; 4b6ce99dd reverted (reached by: CHANGELOG.md, docs/map/files-lib-3.md, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py, 1 left out)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-3045 [FEATURE M, done, 3 steps] Moons yield: normalise and re-admit, a Sampo grid, kill repair, data-fed prompts (T-3042 part 1) — lesson: Fields that steer the pipeli…
- T-3050 [FEATURE L, deferred, 6 steps] Kalevala: many Rune towers at once on every aspect of Sampo, overseen by Väinämöinen, and evolving its own setup
- decision 2026-11-05: [check: python3 plugin/tests/run.py test_moons_scale] Every feature the user asks for that a generator never proposed is traced to the prompt line o…
- similar finished tasks took 3–3 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_kalevala.py, plugin/tests/test_moons_scale.py, plugin/tests/test_small_cards.py
## Preflight
Changed in scope since this was planned (2026-11-05): plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Moons learn from misses: every user feature ask no kept moon predicted is listed with its nearest moon, becomes a blind-spot question in its cells' prompts and a new Sampo-grid area when its subject has none, and a miss rate per generation shows in `sampo genesis moonshot --status` (T-3051).
TITLE: Moons learn from misses (T-3051)
LESSON: Learn from the user's asks, not a hand-written list, and store the match under a digest so the prompt path reads a file and never calls a model.
NUMBERS: none: no live moon store was measured; the miss rate is computed per project at run time.
DOCS: docs/map/files-lib-3.md (a T-3051 line under fmmoonscale).
## Measurements
none: no live moon store was measured; the miss rate is computed per project at run time.
## Lessons
- Learn from the user's asks, not a hand-written list, and store the match under a digest so the prompt path reads a file and never calls a model.
## Files touched
- plugin/tests/test_moons_scale.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/rune.py
- docs/map/files-lib-3.md
- CHANGELOG.md
