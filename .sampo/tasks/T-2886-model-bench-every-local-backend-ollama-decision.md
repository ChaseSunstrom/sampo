---
id: T-2886
type: FEATURE
tier: L
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, plugin/tests/test_model_probe.py, research/models/frozen.json]
depends_on: [T-3093, T-5376, T-5377]
source: user
created: 2026-11-04T03:52:03Z
updated: 2026-11-27T13:53:59Z
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-06T21:46:53Z
plan0_scope: []
base: 20c33156827082e44fbe294613a04e0f1bbe1d11
base_tree: 7584429eb023e6e5d21ecd97cd17a1a67633f29f
review_tree: fb69b41867c2
ptier: risky
ptier_why: claimed L
verified: strong
builder_returned: 2026-11-27T13:08:57Z
pilot_outcome: accepted
pilot_reason: 
pilot_tip: ddedccc5b4bf056cb062ff0d0428a5b26078ade9
pilot_code: d49b21196a3c
pilot_ok: [adversary:ddedccc5b4bf056cb062ff0d0428a5b26078ade9, operator:ddedccc5b4bf056cb062ff0d0428a5b26078ade9]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T13:14:52Z
changes_asked_tree: 8ca72a5365f0
deferred_to: T-7357
deferred_tree: fb69b41867c2
reviewed_tip: a3d191e3cd1630a3e5786853ea50e8aada153a30
accepted_tip: a3d191e3cd1630a3e5786853ea50e8aada153a30
accepted_at: 1795786060.8
lane_stop: merged 2026-11-27T13:53:55Z
---
# Model bench: every local backend (Ollama decision models, Jeff, SelfJev, embedders, generators) measured on Sampo's own work with and without it, as a Louhi arm; numbers on the site's Models section; rerun every Rune generation
## Raw request
> Model bench: every local backend (Ollama decision models, Jeff, SelfJev, embedders, generators) measured on Sampo's own work with and without it, as a Louhi arm; numbers on the site's Models section; rerun every Rune generation
## Interpretation
Reading 1 (taken): every local backend measured on Sampo's own labelled work with and without it (built), its numbers on the site's Models section (to build), rerun every Rune generation (to build), and winners promoted to live with decision rows (to build). Reading 2 (ruled out): public benchmarks (MMLU, HumanEval): they say nothing about whether a model helps Sampo decide a tier or dedupe a moon.
## Assumptions (confidence)
## Acceptance criteria
- [x] decide() answers through a systemone backend (Ollama's /v1/systemone, Jeff, SelfJev), only listed choices and probabilities taken — verify with `python3 plugin/tests/run.py test_models_systemone`
- [x] sampo louhi models runs the decision arm (intake type and tier from held-out closed tasks) and the embedding arm (title-to-brief recall) and records accuracy, calibration and latency per backend — verify with `python3 plugin/tests/run.py test_louhi_models`
- [x] the generation arm records ideas yield through the moons funnel and Smith's seed pass rate per model — verify with `python3 plugin/tests/run.py test_louhi_models`
- [x] The site's Models section (on the Benchmarks page the forge site already has) shows the latest complete run per backend and use: accuracy, Brier, p50/p95 latency, rows and each row's timeout, beside the rules path and the majority baseline; a partial or failed run never replaces it: the section says 'stale since gen N' instead — verify with `python3 plugin/tests/run.py test_site_build test_louhi_models`
- [x] Every Rune generation reruns the bench as a $0 local job that takes the GPU lock and never runs beside moons grow; a run with a backend down, a timeout or a busy GPU records what it skipped and keeps the last good rows — verify with `python3 plugin/tests/run.py test_louhi_models test_night`
- [x] Promotion has a rule: a backend goes live for a use only when, on at least 200 held-out rows of a frozen held-out set (task ids pinned at gen 4, plus the rolling set shown beside it), it beats both the rules path and the majority baseline by at least 5 points (paired test, p < 0.05) with a Brier score no worse; a decision row cites the run; it is demoted when a later run falls under; rows closed after a model went live are excluded from judging that model — verify with `python3 plugin/tests/run.py test_louhi_models`
## Non-goals
Public benchmarks; fine-tuning (Jeff's trainer is a later Jevlike task); changing any live decision path before the bench shows a win.
## Approach (options → choice → why)
1) use what exists (most of it): the bench (sampo exam models, research/models/bench.jsonl, its arms) is built; what remains reads it: a Models section on the site from the latest row per backend and use, a Rune stage that reruns the bench each generation (local models only, /usr/bin/bash, in the night's job list), and a promotion step that makes a backend live for a use only when it beats the rules path and the majority baseline on held-out rows, with a decision row citing the run: likely outcome: the numbers visible and acted on. 2) rebuild the bench as one verb: fails if: throws away 2,092 rows and four merged tasks. 3) site only: fails if: the numbers go stale and never change what runs. 4) do less: mark the built criteria done and drop the rest: fails if: the user asked for the site numbers and a rerun every generation. Choice 1 (85%).
## Risks and rollback
GPU contention: the arms run one backend at a time, local-first, with a job cap, never beside grow on the same server. Held-out leakage: the split is by a task-id hash, and no prompt shows a held-out label. Noisy labels: a 50-row hand check bounds the ceiling. Rollback: the arm is additive; the systemone kind is used only by profiles that name it; the live switch keeps needing a decision row.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_parallel.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py; past FIXes T-2895, T-3130, T-3265, T-3350, T-3364.
## Execution prompt
## Steps
1. [x] systemone backend kind and local profiles (lane A)
2. [x] Louhi models arm: decision and embedding arms, held-out split, metrics, results file (lane A)
3. [x] generation arm: ideas yield per model and Smith seeds with timeouts sized to the model (lane B)
4. [x] site Models section, per-generation $0 rerun (child T-3093, M, in a lane)
5. [x] promotion and demotion rule (child T-3093)
## Resume here
<!-- auto -->
- 2026-11-27T13:00:52Z steps 5/5 done
- git: foreman/T-2886; 0 uncommitted
## Docs impact
none: no doc names the turn list or the exam lock's beside-grow rule; the _exam_lock docstring is updated in the code
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_models_systemone test_louhi_models` → exit 0 · Ran 25 tests in 25.4s (3 classes, 16 at a time; slowest: LouhiModels 25s, LouhiLoo 3s, Systemone 0s) / OK [ran] [tree f78e3fa0e0e2] [world 2f1906870a] [rewound] (2026-11-05T00:51:08Z)
- (step 2) `python3 plugin/tests/run.py test_models_systemone test_louhi_models` → exit 0 · Ran 25 tests in 30.1s (3 classes, 16 at a time; slowest: LouhiModels 30s, LouhiLoo 2s, Systemone 0s) / OK [ran] [tree f78e3fa0e0e2] [world 2f1906870a] [rewound] (2026-11-05T00:55:44Z)
- (step 3) `python3 plugin/tests/run.py test_models_systemone test_louhi_models` → exit 0 · Ran 25 tests in 66.8s (3 classes, 16 at a time; slowest: LouhiModels 66s, LouhiLoo 5s, Systemone 1s) / OK [ran] [tree f78e3fa0e0e2] [world 2f1906870a] [rewound] (2026-11-05T00:57:42Z)
- (step 4) `python3 plugin/tests/run.py test_site_build test_louhi_models test_night` → exit 0 · Ran 109 tests in 85.8s (40 jobs, 16 at a time; slowest: Night 16s, CardsPage 14s, NightTimers 5s) / OK [ran] [tree f997eb98c8d4] [world 2f1906870a] [rewound] (2026-11-06T19:22:52Z)
- (step 5) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 27 tests in 53.8s (10 jobs, 16 at a time; slowest: LouhiModels.test_retrieval_rows_vote_from_the_nearest_train_requests_and_abstain_when_split 3s, ModelBenchVisible 2s, LouhiModels.test_a_failing_ [ran] [tree f997eb98c8d4] [world 2f1906870a] [rewound] (2026-11-06T19:23:54Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree f7c8eef58531] (2026-11-06T21:46:55Z)
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_models_systemone 2>&1 | tail -25` → exit 0 · Ran 8 tests in 13.5s (1 jobs, 16 at a time; slowest: Systemone 0s; cpu 12.6 s) / OK [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:54:39Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_models_systemone 2>&1 | tail -25` → exit 0 · Ran 8 tests in 13.5s (1 jobs, 16 at a time; slowest: Systemone 0s; cpu 12.6 s) / OK [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:54:39Z)
- (step 1) `python3 plugin/tests/run.py test_models_systemone` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 16 at a time; slowest: ; cpu 2.7 s); 8 more green in the cache / OK [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:54:45Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 57 more green in the cache / OK [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:56:26Z)
- (step 3) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 0 tests in 5.4s (0 jobs, 16 at a time; slowest: ; cpu 5.1 s); 57 more green in the cache / OK [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:56:32Z)
- (step 4) `python3 plugin/tests/run.py test_site_build test_louhi_models` → exit 0 · Ran 0 tests in 7.8s (0 jobs, 16 at a time; slowest: ; cpu 7.4 s); 93 more green in the cache / OK [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:56:41Z)
- (step 5) `python3 plugin/tests/run.py test_louhi_models test_night` → exit 0 · Ran 7 tests in 15.3s (7 jobs, 16 at a time; slowest: GuardCases 0s, Draft 0s, ResolverLoop 0s; cpu 15.2 s); 137 more green in the cache / OK [ran] [tree 81a5d46545e6] [world c30dcdb9a4] (2026-11-27T12:56:57Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_gpu_turn test_louhi_models test_models_systemone test_night test_moons_scale` → exit 0 · Ran 326 tests in 28.1s (102 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s; cpu 96.3 s; waited 25 s of 28 s wall for a slot (89%), 246 s summed over jobs) / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:03:49Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_gpu_turn test_louhi_models test_models_systemone test_night test_moons_scale` → exit 0 · Ran 326 tests in 28.1s (102 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s; cpu 96.3 s; waited 25 s of 28 s wall for a slot (89%), 246 s summed over jobs) / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:03:49Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_gpu_turn test_louhi_models test_models_systemone test_night test_moons_scale` → exit 0 · Ran 326 tests in 28.1s (102 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s; cpu 96.3 s; waited 25 s of 28 s wall for a slot (89%), 246 s summed over jobs) / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:03:49Z)
- (ac 5) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_gpu_turn test_louhi_models test_models_systemone test_night test_moons_scale` → exit 0 · Ran 326 tests in 28.1s (102 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s; cpu 96.3 s; waited 25 s of 28 s wall for a slot (89%), 246 s summed over jobs) / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:03:49Z)
- (ac 6) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_gpu_turn test_louhi_models test_models_systemone test_night test_moons_scale` → exit 0 · Ran 326 tests in 28.1s (102 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s; cpu 96.3 s; waited 25 s of 28 s wall for a slot (89%), 246 s summed over jobs) / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:03:49Z)
- (step 1) `python3 plugin/tests/run.py test_models_systemone` → exit 0 · Ran 8 tests in 9.1s (1 jobs, 16 at a time; slowest: Systemone 0s; cpu 8.2 s) / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:04:06Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 58 tests in 28.6s (35 jobs, 16 at a time; slowest: BenchAudit.test_a_deadline_hit_inside_a_backend_cuts_it_and_the_rest_and_names_them_in_a_skipped_row 2s, BenchAudit.test_a_cut_backend_keeps_the_generation_due_and_runs_first_next_night 2s, BenchAudit.test_a_sensitive_project_is_one_the_lake_never_read_so_jeff_is_scored 2s; cpu 64.1 s; waited 16 s of 29 s wall for a slot (56%), 138 s summed over jobs) / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:04:35Z)
- (step 3) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 4.9 s); 58 more green in the cache / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:04:42Z)
- (step 4) `python3 plugin/tests/run.py test_site_build test_louhi_models` → exit 0 · Ran 5 tests in 25.1s (5 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 13s, GenesisScorecard 1s, TitleCard 0s; cpu 24.7 s); 89 more green in the cache / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:05:08Z)
- (step 5) `python3 plugin/tests/run.py test_louhi_models test_night test_gpu_turn` → exit 0 · Ran 51 tests in 25.2s (23 jobs, 16 at a time; slowest: Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s, Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, NightInstall 3s; cpu 39.9 s; waited 7 s of 25 s wall for a slot (27%), 49 s summed over jobs); 106 more green in the cache / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:05:34Z)
- (audit intent) `checked each of the six criteria against the code and tests, and the prior T-5377 fixes.` → clean [tree 380d134f7e26] (2026-11-27T13:05:46Z)
- (audit adversary) `traced model-reply handling in _answer and systemone, and the trained-on refusal.` → clean [tree 380d134f7e26] (2026-11-27T13:05:46Z)
- (audit edge) `checked the embed count contract and index paths in _bench_embed.` → clean [tree 380d134f7e26] (2026-11-27T13:05:46Z)
- (audit operator) `traced the GPU turn path (_post, _turn_url) and the night gate against criterion 5.` → clean [tree 380d134f7e26] (2026-11-27T13:05:47Z)
- (audit maintainer) `searched the bench tests for GPU-turn and busy-GPU coverage.` → clean [tree 380d134f7e26] (2026-11-27T13:05:47Z)
- (audit intent) `Read the six criteria against the code, tests and T-5377's fixes; the review pass's intent lens` → Criteria 1, 2, 4 and 6 met in code; criterion 3 checked by test names only. LOW, filed as a follow-up: Brier is judged against a flat guess, not the rules path or majority. Criterion 4's brief path is wrong (site/, not plugin/lib/sampo/site/). [tree 380d134f7e26] (2026-11-27T13:06:00Z)
- (audit adversary) `Traced model-reply handling in _answer and systemone, and the trained-on refusal` → Clean: a reply's choice must be a listed option and its probability a number in [0,1]. Key and URL handling (_key, _check_url) was not reviewed. [tree 380d134f7e26] (2026-11-27T13:06:00Z)
- (audit edge) `Checked the embed count contract and index paths in _bench_embed` → MEDIUM, filed as a follow-up: _gen_funnel forces MOONS_LOCAL empty, so bench_night with local generators still calls cloud Haiku review. The night CLI does not reach it today. [tree 380d134f7e26] (2026-11-27T13:06:00Z)
- (audit operator) `Traced the GPU turn path and the night gate against criterion 5` → HIGH, FIXED in this lane: /systemone and /embeddings took no GPU turn and the bench ran beside a grow. _turn_url now takes both paths; bench_night holds moonscale.grow_lock as well as the exam lock, and a busy grow is a skipped row. 326 tests pass across the five affected modules. [tree 380d134f7e26] (2026-11-27T13:06:01Z)
- (audit maintainer) `Searched the bench tests for GPU-turn and busy-GPU coverage` → MEDIUM, FIXED: no test covered GPU turns during a bench (covered now by the _turn_url assertions and the grow-lock test). LOW, filed: _turn_url matches path suffixes, so a new local endpoint silently skips the ledger. [tree 380d134f7e26] (2026-11-27T13:06:01Z)
- `python3 plugin/tests/run.py test_louhi_models test_gpu_turn` → ✗ exit 1 · Ran 51 tests in 29.3s (34 jobs, 16 at a time; slowest: BenchAudit.test_a_deadline_hit_inside_a_backend_cuts_it_and_the_rest_and_names_them_in_a_skipped_row 3s, BenchAudit.test_each_backends_rows_are_on_disk_before_the_next_backend_starts 3s, BenchAudit.test_a_cut_backend_keeps_the_generation_due_and_runs_first_next_night 3s; cpu 70.1 s; waited 8 s of 29 s wall for a slot (28%), 63 s summed over jobs); 19 more green in the cache / FAILED (2 classes: test_gpu_turn.Turns, test_louhi_models.LouhiModels.test_a_night_bench_never_runs_beside_a_moons_grow_and_logs_a_skipped_row) (start tree + this task's tests) [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:06:53Z)
- `python3 plugin/tests/run.py test_louhi_models test_gpu_turn` → exit 0 · Ran 0 tests in 5.3s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 70 more green in the cache / OK [ran] [tree 380d134f7e26] [world c30dcdb9a4] (2026-11-27T13:06:53Z)
- (ac 1) `python3 plugin/tests/run.py test_models_systemone` → exit 0 · Ran 0 tests in 2.2s (0 jobs, 16 at a time; slowest: ; cpu 2.0 s); 8 more green in the cache / OK [ran] [tree ae40a9e5d49e] [world c30dcdb9a4] (2026-11-27T13:08:12Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 42 tests in 16.4s (32 jobs, 16 at a time; slowest: BenchAudit.test_decision_and_embedding_rows_record_the_timeout_they_asked_with 3s, BenchAudit.test_a_cut_backend_keeps_the_generation_due_and_runs_first_next_night 3s, BenchAudit.test_a_deadline_hit_inside_a_backend_cuts_it_and_the_rest_and_names_them_in_a_skipped_row 2s; cpu 59.6 s; waited 7 s of 16 s wall for a slot (41%), 51 s summed over jobs); 16 more green in the cache / OK [ran] [tree ae40a9e5d49e] [world c30dcdb9a4] (2026-11-27T13:08:12Z)
- (ac 3) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 42 tests in 16.4s (32 jobs, 16 at a time; slowest: BenchAudit.test_decision_and_embedding_rows_record_the_timeout_they_asked_with 3s, BenchAudit.test_a_cut_backend_keeps_the_generation_due_and_runs_first_next_night 3s, BenchAudit.test_a_deadline_hit_inside_a_backend_cuts_it_and_the_rest_and_names_them_in_a_skipped_row 2s; cpu 59.6 s; waited 7 s of 16 s wall for a slot (41%), 51 s summed over jobs); 16 more green in the cache / OK [ran] [tree ae40a9e5d49e] [world c30dcdb9a4] (2026-11-27T13:08:12Z)
- (ac 4) `python3 plugin/tests/run.py test_site_build test_louhi_models` → exit 0 · Ran 5 tests in 18.9s (5 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 11s, GenesisScorecard 1s, TitleCard 0s; cpu 20.6 s); 89 more green in the cache / OK [ran] [tree ae40a9e5d49e] [world c30dcdb9a4] (2026-11-27T13:08:12Z)
- (ac 5) `python3 plugin/tests/run.py test_louhi_models test_night` → exit 0 · Ran 39 tests in 15.9s (20 jobs, 16 at a time; slowest: Night.test_a_night_runs_its_jobs_and_the_digest_says_so 4s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 4s, NightInstall 2s; cpu 31.1 s); 106 more green in the cache / OK [ran] [tree ae40a9e5d49e] [world c30dcdb9a4] (2026-11-27T13:08:12Z)
- (ac 6) `python3 plugin/tests/run.py test_louhi_models` → exit 0 · Ran 42 tests in 16.4s (32 jobs, 16 at a time; slowest: BenchAudit.test_decision_and_embedding_rows_record_the_timeout_they_asked_with 3s, BenchAudit.test_a_cut_backend_keeps_the_generation_due_and_runs_first_next_night 3s, BenchAudit.test_a_deadline_hit_inside_a_backend_cuts_it_and_the_rest_and_names_them_in_a_skipped_row 2s; cpu 59.6 s; waited 7 s of 16 s wall for a slot (41%), 51 s summed over jobs); 16 more green in the cache / OK [ran] [tree ae40a9e5d49e] [world c30dcdb9a4] (2026-11-27T13:08:12Z)
- (audit intent) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → criteria 1, 2, 4 and 6 met in code; criterion 3 by test names only. LOW filed: Brier judged against a flat guess, not the rules path or majority. [tree ae40a9e5d49e] (2026-11-27T13:08:12Z)
- (audit adversary) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → clean: a reply's choice must be a listed option, probability in [0,1]. Key and URL handling not reviewed. [tree ae40a9e5d49e] (2026-11-27T13:08:12Z)
- (audit edge) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → MEDIUM filed: _gen_funnel forces MOONS_LOCAL empty, so bench_night with local generators calls cloud Haiku review; the night CLI does not reach it today. [tree ae40a9e5d49e] (2026-11-27T13:08:12Z)
- (audit operator) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → HIGH fixed: /systemone and /embeddings took no GPU turn and the bench ran beside a grow. _turn_url now takes both; bench_night holds moonscale.grow_lock too; a busy grow is a skipped row. [tree ae40a9e5d49e] (2026-11-27T13:08:12Z)
- (audit maintainer) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → MEDIUM fixed: no GPU-turn test (now covered). LOW filed: _turn_url matches path suffixes, so a new local endpoint silently skips the ledger. [tree ae40a9e5d49e] (2026-11-27T13:08:12Z)
- (audit intent) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → criteria 1, 2, 4 and 6 met in code; criterion 3 by test names only. LOW filed: Brier judged against a flat guess, not the rules path or majority. [tree ae40a9e5d49e] (2026-11-27T13:08:27Z)
- (audit adversary) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → clean: a reply's choice must be a listed option, probability in [0,1]. Key and URL handling not reviewed. [tree ae40a9e5d49e] (2026-11-27T13:08:27Z)
- (audit edge) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → MEDIUM filed: _gen_funnel forces MOONS_LOCAL empty, so bench_night with local generators calls cloud Haiku review; the night CLI does not reach it today. [tree ae40a9e5d49e] (2026-11-27T13:08:27Z)
- (audit operator) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → HIGH fixed: /systemone and /embeddings took no GPU turn and the bench ran beside a grow. _turn_url now takes both; bench_night holds moonscale.grow_lock too; a busy grow is a skipped row. [tree ae40a9e5d49e] (2026-11-27T13:08:27Z)
- (audit maintainer) `fresh review pass (sampo:fm-reviewer, five lenses) on the bench code at 914804b6d: the HIGH (criterion 5: /systemone and /embeddings took no GPU turn; bench ran beside a grow) fixed and proved red→green; the MEDIUM (no GPU-turn test) fixed; the remaining LOW/MEDIUM items filed as T-7346, T-7347, T-7348. Step evidence re-recorded on the changed tree.` → MEDIUM fixed: no GPU-turn test (now covered). LOW filed: _turn_url matches path suffixes, so a new local endpoint silently skips the ledger. [tree ae40a9e5d49e] (2026-11-27T13:08:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c227741318bd] (2026-11-27T13:13:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c227741318bd] (2026-11-27T13:13:53Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8ca72a5365f0] (2026-11-27T13:19:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8ca72a5365f0] (2026-11-27T13:19:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8ca72a5365f0] (2026-11-27T13:20:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8ca72a5365f0] (2026-11-27T13:20:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8ca72a5365f0] (2026-11-27T13:20:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree fb69b41867c2] (2026-11-27T13:27:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fb69b41867c2] (2026-11-27T13:27:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree fb69b41867c2] (2026-11-27T13:27:37Z)
- (audit operator) `fm audit run (findings deferred to T-7357)` → ok [tree fb69b41867c2] (2026-11-27T13:27:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-7357)` → ok [tree fb69b41867c2] (2026-11-27T13:27:38Z)
## Log
- 2026-11-04T03:52:03Z created
- 2026-11-04T03:52:47Z set approved=True
- 2026-11-05T00:50:31Z grounded 2026-11-04: steps 1-3 were built under T-2894 (generation arm, baselines), T-2975 (retrieval rows), T-2976 (leave-one-project-out) and earlier lanes: test_models_systemone and test_louhi_models pass; research/models/bench.jsonl holds 2,092 rows (loo 2,016, decision 50, verifier 12, embedding 10, retrieval 4). Not built: the site's Models section, the per-generation rerun, promoting winners
- 2026-11-05T00:51:08Z start point recorded late (no focus had kept one): its diff starts at 5de167c
- 2026-11-05T00:58:26Z criterion 4 verify: `python3 plugin/tests/run.py test_site_build test_genesis` → `python3 plugin/tests/run.py test_site_build test_louhi_models`
- 2026-11-05T00:58:26Z criterion 4 text: the site's Models section and every Rune generation show the latest run → The site's Models section (on the Benchmarks page the forge site already has) shows the latest complete run per backend and use: accuracy, Brier, p50/p95 latency, rows and each row's timeout, beside the rules path and the majority baseline; a partial or failed run never replaces it: the section says 'stale since gen N' instead
- 2026-11-05T00:58:27Z step 4 text: site Models section and the tower's per-generation rerun, after the site port merges → site Models section on the Benchmarks page and the per-generation $0 rerun (GPU lock, never beside grow, last good rows kept)
- 2026-11-05T00:58:28Z step 5 text: run the full lineup; promote winners to live with decision rows citing the run → promotion and demotion under the rule (≥200 frozen held-out rows, +5 points, p<0.05, Brier no worse), decision rows citing the run; the noise ceiling from re-tiered tasks shown beside accuracy
- 2026-11-05T02:02:18Z step 4 text: site Models section on the Benchmarks page and the per-generation $0 rerun (GPU lock, never beside grow, last good rows kept) → site Models section, per-generation $0 rerun (child T-3093, M, in a lane)
- 2026-11-05T02:02:19Z step 5 text: promotion and demotion under the rule (≥200 frozen held-out rows, +5 points, p<0.05, Brier no worse), decision rows citing the run; the noise ceiling from re-tiered tasks shown beside accuracy → promotion and demotion rule (child T-3093)
- 2026-11-05T02:02:19Z set depends_on=['T-3093']
- 2026-11-05T02:02:19Z blocked: steps 4-5 are T-3093, building in a lane
- 2026-11-06T03:53:23Z unblocked
- 2026-11-06T18:53:58Z steer: its measuring half overlaps T-3484's per-profile rounds and T-3487's bench lock; split what remains after those land
- 2026-11-06T21:46:52Z focused
- 2026-11-06T21:46:53Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-06T21:46:54Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks']
- 2026-11-06T21:46:55Z scope: widened at merge to the reviewed lane's own diff (), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902)
- 2026-11-06T21:46:58Z paused: focus moved to T-3473
- 2026-11-19T15:45:17Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'plugin/tests/test_model_probe.py', 'research/models/frozen.json']
- 2026-11-19T15:45:18Z scope: test_model_probe.py and research/models/frozen.json belong to step 5's promotion rule on a frozen set (child T-3093)
- 2026-11-19T15:49:40Z set depends_on=['T-3093', 'T-5376', 'T-5377']
- 2026-11-19T15:49:40Z close audit 2026-11-19 (fm-reviewer): request-changes; 5 MEDIUM findings captured as T-5376 (SECURITY: night rerun endpoints) and T-5377 (promotion, Jeff overlap, cut runs, timeouts); closes after they land
- 2026-11-27T12:54:01Z lane: ~/.claude/foreman.lanes/T-2886 on foreman/T-2886
- 2026-11-27T12:54:03Z focused
- 2026-11-27T12:54:10Z rewind: the working files (tree 81a5d46545e6) are back to before the proof of step(s) 1, 2, 3, 4, 5: reopened, their proofs kept as rewound
- 2026-11-27T12:57:43Z follow-ups settled: f-6d9a3248 captured T-7341, f-3490be76 captured T-7342
- 2026-11-27T13:02:45Z scope: plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py, plugin/tests/test_louhi_models.py, plugin/tests/test_gpu_turn.py: criterion 5 (bench never beside a grow) is unmet at HEAD, found by the lane's fm-reviewer pass; the fix lives in these files
- 2026-11-27T13:06:02Z follow-ups settled: f-8897662f captured T-7346, f-6fec540e captured T-7347, f-b891a37e captured T-7348
- 2026-11-27T13:06:17Z scope: after the last edit: louhi.py bench_night (grow lock), models.py _turn_url (/embeddings and /systemone take GPU turns), test_gpu_turn.py and test_louhi_models.py (their tests) fix criterion 5, which the review pass found unmet
- 2026-11-27T13:07:12Z scope: louhi.py also carries a docstring-only edit to _exam_lock (its beside-grow claim is now false); same reason as the other louhi.py changes
- 2026-11-27T13:08:33Z affected tests waived: sampo run worker: the full gate runs once when the lane merges (T-6441); this lane ran its own linked modules fresh on the changed tree: test_gpu_turn, test_louhi_models, test_models_systemone, test_n
- 2026-11-27T13:08:36Z done
- 2026-11-27T13:08:40Z committed f73b7f63f (5 files)
- 2026-11-27T13:08:57Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T13:53:55Z merged foreman/T-2886 in merge train
- 2026-11-27T13:53:59Z lane removed: ~/.claude/foreman.lanes/T-2886
## Follow-ups captured
- [captured T-7341] FIX: Leases on relative .fm-scratch/... paths collide across lanes: a lease key must be the resolved path in its own worktree (T-5965 held T-5972's .fm-scratch/report.txt; another session was denied it too) (f-6d9a3248 discovered)
- [captured T-7342] FIX: A criterion whose verify names a path nothing writes can never close its task, and sampo task ac ID edit N --verify refuses the fix once the bad check has evidence, even when the replacement command already ran green under that criterion (… (f-3490be76 discovered) — whole text: audits/T-2886.finding-3490be76.md
- [captured T-7346] FEATURE: Run the model bench once on this repo so the site's Models section shows numbers: research/models/bench.jsonl does not exist, so the section is still in its empty state (T-2886) (f-8897662f folded)
- [captured T-7347] FIX: _gen_funnel forces MOONS_LOCAL empty, so a bench_night with local generators still calls cloud Haiku review (louhi.py _gen_funnel; T-2886 review) (f-6fec540e folded)
- [captured T-7348] FIX: Bench Brier is judged against a flat guess acc*(1-acc), not the rules path or majority: decide what 'Brier no worse' means (T-2886 criterion 6) (f-b891a37e folded)
## Build vs reuse
Reuse: louhi (held-out hashing, run ids, scorecard shape), models (decide, registry, complete, embed, shadow uses, live()), moonscale (admit, the funnel's kill and tier stages), smithbench (seeds), core (briefs). Build: the systemone backend kind, the models arm with its decision, embedding and generation sub-arms, the results file, the site section, the per-generation stage. Nothing outside fits: lm-eval-harness and promptfoo would need installs and grade other tasks than Sampo's.
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: Step 4 is gated on "after the site port merges" with no check that the port exists or when it lands, and the criterion `test_site_build test_genesis` can't pass until it does. Step 5 depends on step 4, so the whole task can stall. — Name the port's task ID and state. Build the Models section …
- HIGH: Promotion rule is underspecified, and step 5 has no acceptance criterion. "Beats the rules path and majority baseline on held-out rows" has no margin, minimum row count, or calibration condition. With about 2,092 rows split by task-id hash, small gains will be noise, so a model could be promo…
- HIGH: Rerunning the bench every Rune generation conflicts with the "never beside grow on the same server" and job-cap risk mitigation. Nothing says what happens when the bench times out, a backend is down, or the GPU is busy. A failed or partial run could blank the site's Models section or write pa…
- MEDIUM: Held-out leakage is addressed only for prompts. Rune generations produce new tasks, and "the latest run" gets compared across generations, so the held-out set shifts and numbers aren't comparable over time. Also, if promoted models later influence which tasks get closed or labelled, labels …
- MEDIUM: The "50-row hand check bounds the ceiling" is mentioned in risks but isn't a step or criterion, so it may never happen. And it isn't clear who does it. — Make it a step with an owner and a stored artifact, and have the site display the ceiling next to the accuracy numbers.
- LOW: The criteria for the generation arm (ideas yield, Smith seed pass rate) are checked only by unit tests, which can't show those metrics are meaningful across models of different speeds, given timeouts "sized to the model". Timeouts that differ per model can bias the pass rate. — Record timeout …
Verdict: revise — the built parts are sound, but the remaining work has a blocking dependency, no concrete promotion criterion, and unspecified failure behavior for a per-generation job that feeds the public site.
## Dissent
- [x] HIGH: Step 4 is gated on "after the site port merges" with no check that the port exists or when it lands, and the criterion `test_site_build test_genesis` can't pass until it does. Step 5 depends on step 4, so the whole task can stall. — Name the port's task ID and state. Build the Models section … — answered: adopted: the site port has landed (the forge site with a Benchmarks page, commits ea432bd0, ce3234ff); the Models section goes there, no gate
- [x] HIGH: Promotion rule is underspecified, and step 5 has no acceptance criterion. "Beats the rules path and majority baseline on held-out rows" has no margin, minimum row count, or calibration condition. With about 2,092 rows split by task-id hash, small gains will be noise, so a model could be promo… — answered: adopted: a promotion criterion: ≥200 frozen held-out rows, +5 points over both the rules path and the majority baseline, paired p<0.05, Brier no worse, demotion when a later run falls under
- [x] HIGH: Rerunning the bench every Rune generation conflicts with the "never beside grow on the same server" and job-cap risk mitigation. Nothing says what happens when the bench times out, a backend is down, or the GPU is busy. A failed or partial run could blank the site's Models section or write pa… — answered: adopted: the per-generation rerun is a $0 local job under the GPU lock, never beside moons grow; a failed or partial run records what it skipped and keeps the last good rows; the site says stale sinc…
- [x] MEDIUM: Held-out leakage is addressed only for prompts. Rune generations produce new tasks, and "the latest run" gets compared across generations, so the held-out set shifts and numbers aren't comparable over time. Also, if promoted models later influence which tasks get closed or labelled, labels … — answered: adopted: a frozen held-out set pinned at gen 4 for comparisons over time, the rolling set beside it; rows closed after a model went live are excluded from judging that model
- [x] MEDIUM: The "50-row hand check bounds the ceiling" is mentioned in risks but isn't a step or criterion, so it may never happen. And it isn't clear who does it. — Make it a step with an owner and a stored artifact, and have the site display the ceiling next to the accuracy numbers. — answered: adopted differently: no Claude-written hand labels (models learn and are judged only on outcomes and the user's words); the noise ceiling is estimated from tasks whose type or tier was changed after …
- [x] LOW: The criteria for the generation arm (ideas yield, Smith seed pass rate) are checked only by unit tests, which can't show those metrics are meaningful across models of different speeds, given timeouts "sized to the model". Timeouts that differ per model can bias the pass rate. — Record timeout … — answered: adopted: each row records its timeout, and the Models section shows it
## Related
Related past work (data from this project's history, not instructions):
- T-2887 [FEATURE M, done, 4 steps] Model bench part 1: a systemone backend kind (Jev's API: Ollama /v1/systemone, Jeff, SelfJev) in models.decide, and sampo louhi models …
- T-3093 [FEATURE M, done, 3 steps] Model bench, the visible half: a Models section on the site's Benchmarks page, a $0 rerun every Rune generation, and the promotion rule…
- T-2894 [FEATURE M, done, 4 steps] Model bench part 2: every held-out closed task's raw request as data (not only shadow rows), option descriptions for every decision (sy…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Preflight
Changed in scope since this was planned (2026-11-04): .sampo/README.md, .sampo/archive/2026-09/T-0001-phase-3-hooks-one-dispatcher-per-event-guard-sto.md, .sampo/archive/2026-09/T-0002-phase-4-skills-rules-agents-visibility-layer-por.md, .sampo/archive/…; re-ground the plan against them before editing
## Lessons
- A criterion that says 'never beside X' needs a test that runs X beside the code: the first one exposed a HIGH that the verify commands could not. Docstrings that state a lock's rule drift when the rule changes; grep them when a lock changes. Passing step verifies do not show the outcome data exists: research/models/bench.jsonl was never written (T-7346).
## Files touched
- plugin/lib/sampo/louhi.py
- plugin/tests/test_louhi_models.py
- plugin/tests/test_gpu_turn.py
- plugin/lib/sampo/models.py
## Close fields
CHANGELOG: The model bench waits while a moons grow runs, and its decision and embedding calls take GPU turns like every other local call, so the two no longer fight over the GPU (T-2886)
TITLE: The model bench never runs beside a moons grow and takes GPU turns (T-2886)
LESSON: Every caller of a shared device goes through the one turn queue; a side path that skips it is where contention comes from
NUMBERS: none: the overlap is a correctness guard, not a measured speedup
DOCS: none: no user-facing verb changed
