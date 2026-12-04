---
id: T-3310
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-06T04:06:47Z
updated: 2026-11-18T18:16:08Z
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (748) held on the first finish 95% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-18T03:46:36Z
rival_split: true
builder_model: sonnet
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 64
predict_attempts: 1
plan0_at: 2026-11-18T03:47:54Z
plan0_scope: []
builder_returned: 2026-11-18T06:05:15Z
lane_stop: merged 2026-11-18T17:20:06Z
lane_verified: 370a9ae979af28c3a82b6a2a1ef1ae9ea1c69afc
verified: strong
unproven: [docs]
---
# Moons: more and better ideas per hour: parallel generators on every endpoint (local GPU, Jarvis, Haiku), anti-repetition prompts, a kill judge that knows Sampo exists
## Raw request
> Moons: more and better ideas per hour: parallel generators on every endpoint (local GPU, Jarvis, Haiku), anti-repetition prompts, a kill judge that knows Sampo exists
## Interpretation
Reading 1: raise moons per hour by running generators on many endpoints at once (local GPU, Jarvis, Haiku), each at its own slot count, with the funnel's single store lock held only around row writes. Today moonscale.grow() takes store_lock for the whole _grow run, and _grow uses one worker pool sized from the one local profile's slots, with one writer per call from _who("write").
Reading 2: only improve idea quality (anti-repetition prompt, a kill judge that knows Sampo), leaving throughput alone. Ruled out as the whole request: the title says "more and better", and the five criteria include the parallel endpoints and the per-model yield routing.
Chosen: Reading 1 plus the quality items, as the five criteria list. Already built and not to be redone: _hints() (reject themes and 2 kept anchors per kind, T-3045/T-3122), load_picks/_who and bench_writers (a writer pick from a bench), the fill's kept-per-hour yield (T-3122, `moons yield`), and kill-batch parallelism (_judge via pool.map). Missing: Sampo context in KILL_SYSTEM (it says nothing of what Sampo is), over-used opener/phrase avoid-list, anchors from distant cells, per-model yield and routing in grow, a pool beside the wild tier for low/medium moons.
## Assumptions (confidence)
## Acceptance criteria
- [x] moons grow runs generators on the local GPU model, Jarvis and Haiku at once (the store lock held only around writes, not the whole run), each endpoint at its own slot count — verify with `python3 plugin/tests/run.py test_moons_scale`
- [x] each batch prompt carries the kept set's most over-used openers and phrases as things to avoid (learned from kept titles, never a fixed list) and 3 kept moons from distant cells as anchors to differ from; a test shows the avoid list comes from the data — verify with `python3 plugin/tests/run.py test_moons_scale`
- [x] the kill judge's prompt says what Sampo is and already has, so a Sampo-subject moon is never killed as 'a hypothetical system that does not exist' (20+ such kills on 2026-11-06) — verify with `python3 plugin/tests/run.py test_moons_scale`
- [x] sampo moons yield shows kept per hour and survival per generator model, and the run routes more batches to the model with the best kept-per-hour — verify with `python3 plugin/tests/run.py test_moons_scale`
- [x] low and medium tier ideas are kept too when they are unique (embedding-distinct from every kept moon), in their own pool beside the wild ones, so the implementation queue can draw on them; the 10,000 count stays the wild tier unless the user says otherwise — verify with `python3 plugin/tests/run.py test_moons_scale`
## Non-goals
## Approach (options → choice → why)
A complete version has: each endpoint running its own generator loop at its own slots, the store lock taken only per write, a batch prompt with data-derived avoid-phrases and distant anchors, a kill judge that states what Sampo is, yield per model steering the next batches, and a separate pool for unique low and medium moons.
1) Extend what exists in plugin/lib/sampo/moonscale.py in five small changes. The store lock in _grow moves from around grow() to around add() only, and the single ThreadPoolExecutor(workers) becomes one pool per endpoint from models.for_purpose and _locals, each sized by its profile "slots". _hints() also gives the most frequent title openers and bigrams among kept titles (counted, not listed) and 3 kept anchors from cells far from the current one. KILL_SYSTEM and REPAIR_SYSTEM get one Sampo paragraph built from rune and coverage facts, not a constant that goes stale. Kept moons per generator model per hour, counted from the rows' model field and the fate store, weigh the batch split. Low and medium unique moons keep their own pool file. likely outcome: all five criteria met with test_moons_scale tests; fails if: the store's lock is also assumed by _keep and the promote paths that call grow (T-3081's re-entrant lock), so the narrower lock needs a test with two threads.
2) Do less, using what exists unchanged: bench_writers already picks the best writer by kept-per-call and load_picks feeds _who("write"); run it more often and add the Sampo line to the kill prompt. likely outcome: the kill-judge bug (20+ false kills) is fixed cheaply; fails if: throughput and repetition stay unchanged, so criteria 1, 2, 4 and 5 stay open.
3) Build a separate parallel generator process per endpoint that writes candidate files the funnel later ingests. likely outcome: full parallelism with no lock work; fails if: a second ingest path bypasses add() and admit(), and duplicates the funnel's exact-dedupe order.
Choice 1 (70%): it reuses admit, add, _hints and _who and changes only the lock scope and the pool; option 2's bench stays as the seed for the yield routing.
Cold rival read: the lock narrowing is the risky part. If grow() relies on holding the store lock across read-dedupe-write, two endpoint pools can admit the same title twice, and the funnel's exact dedupe runs too late to stop it. The builder writes the two-thread duplicate test first; if it can't be made green with the lock around add() alone, it keeps the wide lock and ships the other four changes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_moons_scale.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/core.py; past FIXes T-3152.
## Execution prompt
## Steps
1. [x] failing tests for the four criteria
2. [x] store lock around writes; endpoint pool with slots
3. [x] avoid-list + anchors in the batch prompt; Sampo context in the kill judge
4. [x] yield per model and routing
## Resume here
<!-- auto -->
- 2026-11-18T05:43:29Z step 1/4: failing tests for the four criteria
- git: worktree-agent-ae28c538c13fd76dd; 2 uncommitted: plugin/lib/sampo/moonscale.py, plugin/tests/test_moons_scale.py
- touched since last checkpoint: docs/map/files-lib-3.md, plugin/lib/sampo/cli.py, .fm-scratch/shape.sh, plugin/tests/test_moons_scale.py, plugin/lib/sampo/moonscale.py
## Docs impact
docs/map/files-lib-3.md
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_moons_scale -k ConcurrentWrites` → ✗ exit 1 · Ran 3 tests in 3.5s (1 jobs, 8 at a time; slowest: ConcurrentWrites 1s; cpu 1.3 s) / FAILED (1 classes: test_moons_scale.ConcurrentWrites) [ran] [tree f65a04426a46] [world c30dcdb9a4] (2026-11-18T04:42:44Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_moons_scale -k ParallelEndpoints -k ConcurrentWrites -k Grow -k Store -k Keep` → exit 0 · Ran 38 tests in 32.0s (13 jobs, 8 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 6s, StoreLock 3s, KeepGrow 2s; cpu 6.9 s; waited 28 s of 32 s wall for a slot (89%), 142 s summed over jobs) / OK [ran] [tree 6d2713656ab3] [world c30dcdb9a4] (2026-11-18T04:50:08Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_moons_scale -k Variety -k SampoJudge` → exit 0 · Ran 8 tests in 2.3s (2 jobs, 8 at a time; slowest: Variety 1s, SampoJudge 0s; cpu 1.4 s) / OK [ran] [tree 8e2b79414fda] [world c30dcdb9a4] (2026-11-18T04:50:58Z)
- (step 4) `nice -n 10 python3 plugin/tests/run.py test_moons_scale -k YieldRouting -k LowPool -k Writers` → exit 0 · Ran 18 tests in 3.5s (3 jobs, 8 at a time; slowest: Writers 1s, YieldRouting 1s, LowPool 0s; cpu 2.1 s) / OK [ran] [tree f04f844fd07b] [world c30dcdb9a4] (2026-11-18T05:02:54Z)
- (audit intent) `fm-reviewer pass on 4ce6b173b; its five findings re-read in 8602b8109 (moonscale.py grow, flush, commit, grow_lock, yield table)` → parallel generators per endpoint, anti-repetition steer, Sampo-aware kill judge, yield routing and the low pool as asked; Haiku spend capped per run and per day, --local-only keeps it free [tree 21b52b2073ae] (2026-11-18T05:59:10Z)
- (audit edge) `reviewer: the store held past the write wait with batches in flight, a model with no history, a second grow on one store, many one-row batches` → replies kept and retried to WRITE_DEADLINE, then drained once and the rest counted lost (GrowHeld 0 and 3 lost); under 10 decided rows a model gets the mean weight; a held grow lock exits busy with 0 calls; tier reps built once [tree 21b52b2073ae] (2026-11-18T05:59:11Z)
- (audit adversary) `kept moons quoted back into generator prompts as anchors` → anchors labelled past data, never instructions (asserted 4 times); they steer away from repeats and are never run [tree 21b52b2073ae] (2026-11-18T05:59:11Z)
- (ac 1) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 8 tests in 9.1s (2 jobs, 8 at a time; slowest: Funnel 1s, Embed 0s; cpu 6.6 s); 134 more green in the cache / OK [ran] [tree d1182945bbc5] [world c30dcdb9a4] (2026-11-18T18:15:09Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 8 tests in 9.1s (2 jobs, 8 at a time; slowest: Funnel 1s, Embed 0s; cpu 6.6 s); 134 more green in the cache / OK [ran] [tree d1182945bbc5] [world c30dcdb9a4] (2026-11-18T18:15:09Z)
- (ac 3) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 8 tests in 9.1s (2 jobs, 8 at a time; slowest: Funnel 1s, Embed 0s; cpu 6.6 s); 134 more green in the cache / OK [ran] [tree d1182945bbc5] [world c30dcdb9a4] (2026-11-18T18:15:09Z)
- (ac 4) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 8 tests in 9.1s (2 jobs, 8 at a time; slowest: Funnel 1s, Embed 0s; cpu 6.6 s); 134 more green in the cache / OK [ran] [tree d1182945bbc5] [world c30dcdb9a4] (2026-11-18T18:15:09Z)
- (ac 5) `python3 plugin/tests/run.py test_moons_scale` → exit 0 · Ran 8 tests in 9.1s (2 jobs, 8 at a time; slowest: Funnel 1s, Embed 0s; cpu 6.6 s); 134 more green in the cache / OK [ran] [tree d1182945bbc5] [world c30dcdb9a4] (2026-11-18T18:15:09Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_moons_scale -k ConcurrentWrites` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 8 at a time; slowest: ConcurrentWrites 1s; cpu 0.9 s) / OK [ran] [tree d1182945bbc5] [world c30dcdb9a4] (2026-11-18T18:15:09Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree d1182945bbc5] [world c30dcdb9a4] (2026-11-18T18:15:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8602b8109)` → as recorded before the merge, after lane tip 8602b8109 [tree d1182945bbc5] (2026-11-18T18:15:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8602b8109)` → as recorded before the merge, after lane tip 8602b8109 [tree d1182945bbc5] (2026-11-18T18:15:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8602b8109)` → as recorded before the merge, after lane tip 8602b8109 [tree d1182945bbc5] (2026-11-18T18:15:09Z)
## Log
- 2026-11-06T04:06:47Z created
- 2026-11-18T03:46:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3310.builder.md
- 2026-11-18T03:47:02Z builder slot freed
- 2026-11-18T03:47:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3310.builder.md
- 2026-11-18T03:47:13Z builder slot freed
- 2026-11-18T03:47:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3310.builder.md
- 2026-11-18T03:47:54Z focused
- 2026-11-18T03:47:54Z predicted from its closes: 64 min, 1 attempt(s)
- 2026-11-18T05:38:24Z close fields from the sampo:fm-builder's report: changelog, title, numbers, docs
- 2026-11-18T05:58:38Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-18T05:59:11Z noticed by the builder: _keep has no busy in _STOPS, so a keep run does not end when a grow round stops busy; and hook runs over 180 s move to the background under load
- 2026-11-18T17:20:06Z merged worktree-agent-ae28c538c13fd76dd in merge train
- 2026-11-18T17:46:23Z verified: the full suite is green on 63e4ad8b3, which contains 370a9ae97
- 2026-11-18T18:15:44Z done
- 2026-11-18T18:16:02Z committed 24ebaeb49 (1 file)
- 2026-11-18T18:16:08Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae28c538c13fd76dd
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: "Moons" is an existing idea-generation pipeline inside Sampo/foreman (probably under `plugin/lib/sampo/`, with outputs landing in `.sampo/research/`). The request is to scale it by running several generators concurrently, one per backend (local GPU, Jarvis, Haiku), merging their outputs,…
- "Moons" is a new feature, not an existing one, so it would need creating from scratch. The map shows no such module, so this reading is only a fallback if a search for "moon" finds nothing.
- "Better" refers mainly to the judge: the aim is a precision/recall gain in what survives, and the parallel generators are secondary. Then the work centres on the judge's prompt and its Sampo-awareness, and parallelism is optional.
- "Jarvis" is an existing named endpoint or host (config or a client in `plugin/lib/`) rather than a model. It could be unreachable or undefined here, and then "every endpoint" means only whatever endpoints are actually configured.
Approaches:
- Locate the Moons entry point (grep `moon` in `plugin/lib/` and `plugin/bin/fm`) and its endpoint-call layer. Wrap the per-endpoint calls in a concurrent fan-out (`concurrent.futures` or asyncio, whichever the code already uses), with a per-endpoint timeout and an independent failure path. Then merg…
- Implement anti-repetition as prompt context, not just post-filtering: feed each generator the titles of recent ideas already in the Moons store and the killed list. Add a cheap lexical or embedding similarity gate before the judge so duplicates never cost a judge call.
- Give the kill judge a compact Sampo capability digest that is generated, not hand-written (for example from `plugin/bin/sampo --help`, CLI subcommands in `plugin/lib/sampo/cli.py`, and the agents in `plugin/agents/`). The judge prompt would then carry an explicit "already exists in Sampo → kill, ci…
- Use a different model family for the judge than for the generators, so Haiku is not grading its own output. Keep each generator's identity on every idea so per-endpoint yield can be measured.
Failure modes:
- The Sampo digest goes stale or grows too big for the judge's context. The judge then either kills genuinely new ideas because it misreads the digest, or lets through ideas for features added since the digest was built. This turns on how the digest is produced and where it is refreshed.
- Parallel writers collide on the shared idea store or ledger under `.sampo/research/` (interleaved appends, duplicate IDs, a race between dedupe and write). Heterogeneous endpoints also return different output shapes, so one local-GPU model that emits malformed JSON can poison a merge.
- Anti-repetition over-corrects. Stuffing prior titles into every prompt pushes generators toward odd, low-quality ideas to avoid overlap, and it inflates prompt tokens on the local GPU. Quality per hour may drop even while volume rises.
- An unreachable endpoint (Jarvis offline, GPU busy) stalls the whole batch if the fan-out waits on all workers, or it silently skews the mix toward Haiku, which costs money. The budget and the `fm doctor` and `plugin/tests/run.py` gates would not catch either one without a new test.
## Dissent
- [x] rival reading: Likeliest: "Moons" is an existing idea-generation pipeline inside Sampo/foreman (probably under `plugin/lib/sampo/`, with outputs landing in `.sampo/research/`). The request is to scale it by running several generators concurrently, one per backend (local GPU, Jarvis, Haiku), merging their outputs,… — answered: adopted: that is the plan; moonscale.py is the existing pipeline, extended in place — answered: rejected: moonscale.py exists (grounded by the planner), so nothing is built from scratch — answered: adopted in part: the kill judge's Sampo paragraph is one of the five changes; parallelism stays, since throughput is criterion 1 — answered: adopted: endpoints come from models.for_purpose and _locals, so only configured, reachable ones get a pool — answered: adopted: one pool per endpoint with its own slots; an endpoint's failure stays in its own pool — answered: adopted: the Sampo paragraph is built from rune and coverage facts, generated, not hand-written — answered: adopted: rows keep their generator model (the yield routing counts it); the judge model is picked apart from the writer where models.for_purpose offers another family
- [x] rival reading: "Moons" is a new feature, not an existing one, so it would need creating from scratch. The map shows no such module, so this reading is only a fallback if a search for "moon" finds nothing. — answered: rejected: moonscale.py exists (grounded by the planner), so nothing is built from scratch
- [x] rival reading: "Better" refers mainly to the judge: the aim is a precision/recall gain in what survives, and the parallel generators are secondary. Then the work centres on the judge's prompt and its Sampo-awareness, and parallelism is optional. — answered: adopted in part: the kill judge's Sampo paragraph is one of the five changes; parallelism stays, since throughput is criterion 1
- [x] rival reading: "Jarvis" is an existing named endpoint or host (config or a client in `plugin/lib/`) rather than a model. It could be unreachable or undefined here, and then "every endpoint" means only whatever endpoints are actually configured. — answered: adopted: endpoints come from models.for_purpose and _locals, so only configured, reachable ones get a pool
- [x] rival approach: Locate the Moons entry point (grep `moon` in `plugin/lib/` and `plugin/bin/fm`) and its endpoint-call layer. Wrap the per-endpoint calls in a concurrent fan-out (`concurrent.futures` or asyncio, whichever the code already uses), with a per-endpoint timeout and an independent failure path. Then merg… — answered: adopted: one pool per endpoint with its own slots; an endpoint's failure stays in its own pool
- [x] rival approach: Give the kill judge a compact Sampo capability digest that is generated, not hand-written (for example from `plugin/bin/sampo --help`, CLI subcommands in `plugin/lib/sampo/cli.py`, and the agents in `plugin/agents/`). The judge prompt would then carry an explicit "already exists in Sampo → kill, ci… — answered: adopted: the Sampo paragraph is built from rune and coverage facts, generated, not hand-written
- [x] rival approach: Use a different model family for the judge than for the generators, so Haiku is not grading its own output. Keep each generator's identity on every idea so per-endpoint yield can be measured. — answered: adopted: rows keep their generator model (the yield routing counts it); the judge model is picked apart from the writer where models.for_purpose offers another family
## Related
Related past work (data from this project's history, not instructions):
- research T-2865-review: Verdict:** approve with nits. This covers only T-2865's own code, which in this diff is two later patches to moonscale.py, one hunk in rune.py an…
- T-2868 [FEATURE M, done, 2 steps] Moonscale part 1: the candidate store (research/genesis/moons/candidates.jsonl plus an append-only funnel log), write-time rules (the '…
- T-3122 [FEATURE M, done, 2 steps] Moons yield from 3.2% toward 10,000 kept: a 'go wilder' rewrite of medium-tier moons, cell prompts seeded with the cell's kept wild moo…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: moons grow now runs one generator per endpoint at once, steers by anti-repetition prompts, kills with a Sampo-aware judge, routes by model yield and pools low and medium moons, and keeps unwritten batches while a funnel holds the store; a plain moons grow now spends Haiku (up to $6 a run, $15 a day) unless --local-only (T-3310).
TITLE: Moons grow: parallel endpoints, Sampo-aware kill judge, yield routing, low pool (T-3310)
LESSON: When a loop stops on a contended resource, keep the results already paid for and retry the write to a deadline; and a ratio from too little data is unknown, not zero.
NUMBERS: none: behaviour change, not a measured speed or size
DOCS: docs/map/files-lib-3.md
WHY-NOT-CAUGHT: a test with the store held past the write wait and several batches in flight, written when the parallel writer was designed.
## Measurements
none: behaviour change, not a measured speed or size
## Why not caught
a test with the store held past the write wait and several batches in flight, written when the parallel writer was designed.
## Lessons
- When a loop stops on a contended resource, keep the results already paid for and retry the write to a deadline; and a ratio from too little data is unknown, not zero.
## Plan gaps
- failed first: step 1 failing tests for the four criteria
## Files touched
- plugin/tests/test_moons_scale.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/rune.py
- docs/map/files-lib-3.md
- plugin/lib/sampo/cli.py
- .fm-scratch/shape.sh
