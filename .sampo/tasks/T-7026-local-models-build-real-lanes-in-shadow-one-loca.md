---
id: T-7026
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/shadow.py, plugin/lib/sampo/localruns.py, site/stats.py, site/build.py, site/data/stats.json, plugin/tests/test_local_shadow.py]
depends_on: []
source: user
created: 2026-11-27T00:06:17Z
updated: 2026-12-03T13:42:16Z
asked: derived
batch: [T-3117, T-4168, T-6091, T-5385]
builder_model: haiku
base: 6210503bf3c63c9d8daf267a1490d48c5b948114
base_tree: b5ae4b72bb925793dd46898dea42ff5ecdaa7af3
predict_minutes: 27
predict_attempts: 1
plan0_at: 2026-11-27T00:08:37Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (916) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-29T18:26:09Z
review_tree: 909799eff89e
pilot_tip: c8126349931f30eed5fbf20cb39ec6701a097dd8
pilot_code: f763ae50c11c
pilot_ok: []
pilot_done_at: 2026-11-29T18:31:05Z
pilot_exc_tip: f8b790c9d4865e4ef9e96bc1aa7a9f59310f5b68
pilot_exc_tries: 1
pilot_done_for: 2026-11-29T18:26:09Z
pilot_done_tip: f8b790c9d4865e4ef9e96bc1aa7a9f59310f5b68
pilot_outcome: exception
pilot_started: 1795753352
resolves: [changes_asked@2026-11-27T04:06:49Z, changes_asked@2026-11-27T04:22:32Z, uncommitted@2026-11-27T04:30:42Z]
changes_asked: a713bc1f16396984d
changes_asked_tree: 909799eff89e
deferred_to: T-8021
deferred_tree: 6cec8ee6a9b3
ptier: normal
ptier_why: claimed M; 15 files; 7785 changed lines; no linked test for plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/localruns.py, 6 left out
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (the fix session edited a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
plan_verify: [python3 -m pytest plugin/tests/test_local_shadow.py -q, python3 -m pytest plugin/tests/test_site_build.py -q, python3 site/build.py]
verified: strong
unproven: [meaning]
pilot_inputs: 613376ef603fc24d0bb93d929e10fd4a9c94e26155cbdc93ca97ede7d40164ec
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a85c13e6528560f2a
lane_branch: worktree-agent-a85c13e6528560f2a
changes_asked_at: 2026-12-02T00:55:38Z
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T18:31:05Z
parked_tip: 8df29f714c4d9f5aa6cc2dce79f1493d9377758d
parked_for: T-9523
dead_ask_said: 8df29f714c4d9f5aa6cc2dce79f1493d9377758d
---
# Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
## Raw request
> T-3117: Local lane: Smith on a local model (the 27B first) works real S tasks from Sampo's own queue in a lane worktree beside the Claude builders; the main thread reviews each diff like a builder's and merges what passes; every miss (bad plan, loop, wrong edit, refused gate) is read from its journal and becomes a captured Sampo fix; a scoreboard per model (landed, reworked, failed, by cause) on the live page shows whether Sampo is genuinely making local models better. User 2026-11-05: 'have you tried using the local models for tasks with you? like the qwen 3.8 27b model for tasks? so you can see its output and help improve sampo to make sure its genuinely better'
> T-4168: FEATURE!: local models do real queue work in every session and are measured against Claude: each planned S/M task can be built by a local model in a lane (sampo code --task); every run records model, task type and tier, first-pass verify, fix rounds, wall time, review findings and whether it landed, next to the same numbers for Claude builders; each local failure is read for its cause and becomes a Sampo improvement (scaffold, brief shape, check, tool), re-run to prove the gain; a standing scoreboard shows the gap to Claude per task type closing; the same in parlor and JARVIS through the sync. User 2026-11-10: 'use local models like you are going to, and measure their performance and keep improving sampo massively so it allows them to reach your capability and intelligence, do that for all sessions as well'
> T-6091: FEATURE: Local-vs-Claude builder parity record: every lane built by the local model, and every lane escalated from it, records first-pass verify, review rounds, train result and post-land follow-ups next to the Claude-built lanes of the same class, and sampo cost shows the two rates side by side with the share of lanes built locally
> CONTEXT: the user (2026-11-22 20:2x): "can you try to use local models and JARVIS as much as possible? one, because usage is running low, and also, we want to make sure they match the same quality as you, etc."
> CONTEXT: measured today: 3 local (--model local) builder runs: 1 returned a commit (T-5949), 2 stopped at the 1800 s deadline (T-5965 with 0 fix rounds after a verify that matched no test; T-5907 before step 1 was done)
> DONE-WHEN: sampo cost --local-parity shows per lane class the local and Claude first-pass rates, review rounds and the local share, from real lane records
> T-5385: "can you make the github pages website showcase the benchmarks on the main page with the improvements sampo does with local models and what not? also yea, keep making improvements to sampo no matter what to keep improving the local models performance in anything" (user, 2026-11-19)
## Interpretation
Reading 1: do T-3117, T-4168, T-6091, T-5385 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-7026. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper. Standing limits that shape every member: local models stay OFF the lane critical path (a local build is a shadow: never merged, never waited on, niced, only when the local server is idle); no Claude-model exam or bench runs (the site shows data already recorded); model names appear publicly only as family+size.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3117/T-4168: a returned S lane gets one shadow local build in a throwaway worktree (never merged, niced, skipped with a logged reason when the local server is busy or absent), graded by the lane's named tests, and logged as one local_build_parity event — verify with `python3 plugin/tests/run.py test_local_shadow`
- [x] T-4168: each shadow run records model (family+size), task type, lane class, tests pass, review verdict, wall time and tokens, and a weekly rollup lists which classes a local model matches Claude on — verify with `python3 plugin/tests/run.py test_local_shadow -k Record`
- [x] T-6091: sampo cost --local-parity shows per lane class the local and Claude first-pass rates, review rounds and the local share, from real lane records — verify with `python3 plugin/tests/run.py test_cost -k LocalParity`
- [x] T-5385: stats.py exports the exam's graded goal-set runs and the local_build_parity rollup as stats.json: one row per arm per run, models only as family and size labels — verify with `python3 plugin/tests/run.py test_site_sections -k Proving`
- [x] T-5385: build.py draws the landing page's benchmarks section from that data, and leaves it out cleanly when there is none — verify with `python3 plugin/tests/run.py test_site_build -k Proving`
- [x] T-5385: the built page shows it at desktop and phone width with nothing cut or overlapping, in both themes, checked from screenshots — verify with `python3 plugin/tests/run.py test_site_sections -k ProvingLayout`
## Non-goals
## Approach (options → choice → why)
1. Shadow local builds beside real Claude lanes: when a Claude lane returns for an S task, a niced background job runs `sampo code --task ID --lane` (the existing Smith path) on the same brief in its own throwaway worktree, grades its tip with the lane's own named tests and the existing local reviewer, and logs one local_build_parity event (task, lane class, model family+size, tests pass, files touched overlap, review verdict, wall time, tokens); never merged. Likely outcome: real per-class parity numbers with zero effect on lane speed. Fails if: the local server is busy or slow (then it skips and logs 'skipped: busy', never queues behind lanes). 2. Let local models build real S lanes that land (T-3117 as written). Fails if: locals are slow here (2026-11-25 rule: off the critical path until parity AND speed match) - ruled out now; option 1 produces the measurement that later promotes it. 3. Do less: only extend `sampo cost --local-parity` (T-6089 reviewer parity) with a builder section fed by past `sampo code` runs in the ledger. Fails if: there are too few past runs to say anything per class. 4. Use what exists: Smith's own bench (smithbench.py) on fixed fixtures. Fails if: fixtures are not real queue work, which is what T-4168 asks for. Choice 1 (75%): it is option 3's report plus a steady real-task feed, using `sampo code --task --lane`, lanepilot's local reviewer and parity_rows' event shape; T-5385 then renders stats from these events plus the exam's recorded graded runs.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cost.py, plugin/tests/test_localruns.py, plugin/tests/test_cost.py, plugin/tests/test_site_sections.py, plugin/tests/test_site_claims.py.
## Execution prompt
## Steps
1. [x] Failing tests first for all members: test_local_shadow (new), test_cost -k LocalParity, test_site_sections/test_site_build -k Proving
2. [x] T-3117/T-4168: shadow local build after an S lane returns (sampo code --task ID --lane in a throwaway worktree, niced, busy-skip), graded by the lane's tests, local_build_parity event
3. [x] T-6091: sampo cost --local-parity builder section per lane class (first-pass rate, review rounds, local share) beside the T-6089 reviewer rows
4. [x] T-5385: stats.py proving export (exam graded runs + parity rollup, re-grades collapsed, public model labels), tests first
5. [x] T-5385: site renders the section (pairs, the local climb, false done, cost, where local trails), after the hero; styles and reveal
6. [x] T-5385: refresh stats.json, build, screenshot desktop and phone in both themes, fix what the shots show
## Resume here
<!-- auto -->
- 2026-12-02T00:54:37Z steps 6/6 done
- git: worktree-agent-a85c13e6528560f2a; 2 uncommitted: plugin/lib/sampo/shadow.py, plugin/tests/test_local_shadow.py
- ruled out: data (fills were 0 because bars were restyled, values right)
## Docs impact
none: the page trails line and the cost output are self-describing; no doc names the landed rule or the trails rule
## Verification evidence
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → ✗ exit 1 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.LocalParity) [ran] [tree fd5404b95ae3] [world c30dcdb9a4] (2026-11-27T00:10:29Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 5 tests in 1.3s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.1 s) / OK [ran] [tree 7a8949815e68] [world c30dcdb9a4] (2026-11-27T00:10:50Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 5 tests in 1.3s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.1 s) / OK [ran] [tree 7a8949815e68] [world c30dcdb9a4] [rewound] (2026-11-27T00:10:50Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → ✗ exit 1 · Ran 10 tests in 5.2s (3 jobs, 16 at a time; slowest: Record 0s, ShadowGrade 0s, ShadowSkip 0s; cpu 5.1 s) / FAILED (1 classes: test_local_shadow.Record) [ran] [tree cffb595005c8] [world c30dcdb9a4] (2026-11-27T00:11:26Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 10 tests in 5.2s (3 jobs, 16 at a time; slowest: ShadowGrade 0s, Record 0s, ShadowSkip 0s; cpu 5.1 s) / OK [ran] [tree 542009022508] [world c30dcdb9a4] (2026-11-27T00:11:38Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 10 tests in 5.2s (3 jobs, 16 at a time; slowest: ShadowGrade 0s, Record 0s, ShadowSkip 0s; cpu 5.1 s) / OK [ran] [tree 542009022508] [world c30dcdb9a4] [rewound] (2026-11-27T00:11:38Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 10 more green in the cache / OK [ran] [tree 4843ea585827] [world c30dcdb9a4] (2026-11-27T00:13:08Z)
- (step 3) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 10 more green in the cache / OK [ran] [tree 4843ea585827] [world c30dcdb9a4] [rewound] (2026-11-27T00:13:08Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.0 s) / OK [ran] [tree 4843ea585827] [world c30dcdb9a4] (2026-11-27T00:13:10Z)
- (step 4) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 5 tests in 1.2s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.0 s) / OK [ran] [tree 4843ea585827] [world c30dcdb9a4] [rewound] (2026-11-27T00:13:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d014aad6e33b] (2026-11-27T04:20:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 79b8283c3d45] (2026-11-27T04:22:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 56e315178b8d] (2026-11-27T04:37:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a2db1dd901ce] (2026-11-27T04:43:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8b4d1aa1ddc5] (2026-11-27T04:46:15Z)
- (audit intent) `fm audit run (findings deferred to T-7142)` → ok [tree 8b4d1aa1ddc5] (2026-11-27T04:46:15Z)
- (audit adversary) `fm audit run (findings deferred to T-7142)` → ok [tree 8b4d1aa1ddc5] (2026-11-27T04:46:16Z)
- (step 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 5 tests in 1.4s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.2 s) / OK [ran] [tree a168f1b78c5a] [world c30dcdb9a4] [rewound] (2026-11-27T07:14:50Z)
- (ac 5) `python3 plugin/tests/run.py test_site_build -k Proving 2>&1 | grep -v "^$" | tail -15` → ✗ exit 1 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.2 s) / FAILED (1 classes: test_site_build.ProvingBuild) [ran] [tree 6ab386842bd6] [world c30dcdb9a4] (2026-11-27T07:18:24Z)
- (step 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 11.7s (1 jobs, 16 at a time; slowest: ProvingLayout 10s; cpu 23.1 s) / OK [ran] [tree f57206297b81] [world c30dcdb9a4] [rewound] (2026-11-27T07:19:58Z)
- (audit intent) `fm audit run (findings deferred to T-7224)` → ok [tree f9beb9245f35] (2026-11-27T07:32:17Z)
- (audit adversary) `fm audit run (findings deferred to T-7224)` → ok [tree f9beb9245f35] (2026-11-27T07:32:18Z)
- (audit edge) `fm audit run (findings deferred to T-7224)` → ok [tree f9beb9245f35] (2026-11-27T07:32:19Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → ✗ exit 1 · Ran 15 tests in 23.7s (2 jobs, 16 at a time; slowest: ShadowReview 0s, Record 0s; cpu 18.4 s); 34 more green in the cache / FAILED (1 classes: test_local_shadow.Record) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:00Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → ✗ exit 1 · Ran 13 tests in 12.7s (1 jobs, 16 at a time; slowest: Record 0s; cpu 11.0 s); 36 more green in the cache / FAILED (1 classes: test_local_shadow.Record) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:38:14Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Record` → ✗ exit 1 · Ran 13 tests in 1.9s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.2 s) / FAILED (1 classes: test_local_shadow.Record) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:18Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:38:21Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 16.7s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.4 s; waited 15 s of 17 s wall for a slot (87%), 15 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:38:40Z)
- (ac 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 24.0s (2 jobs, 16 at a time; slowest: ProvingLayout 18s, ProvingData 1s; cpu 16.1 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:39:14Z)
- (step 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 39.4s (2 jobs, 16 at a time; slowest: ProvingLayout 34s, ProvingData 0s; cpu 17.0 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:39:57Z)
- (ac 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 6 tests in 3.4s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:03Z)
- (step 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 6 tests in 5.3s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.3 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:40:12Z)
- (ac 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 20.2s (1 jobs, 16 at a time; slowest: ProvingLayout 18s; cpu 18.0 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:40:39Z)
- (step 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 15.6s (1 jobs, 16 at a time; slowest: ProvingLayout 14s; cpu 16.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:40:56Z)
- (audit intent) `Read shadow.py run/_watch/grade/_run_named and the rollup (~line 167) against acceptance criteria 1-6; ran test_local_shadow -k Record on trunk` → fail: the rollup counts only graded rows, but 3 Record tests are red on trunk (KeyError 'S/feature'; a row before grade counted as a match figure; 'qwen 27b' missing from the shadow text), so ac 2 is not proven [tree 1a93bd215ca8] (2026-11-29T02:42:25Z)
- (audit adversary) `Read shadow.py run() and _run_named(): the niced child is started with _clean_env(), which keeps the user's HOME, so model-written build code runs unsandboxed with access to the real home; _run_named alone uses a fresh HOME for the tests` → fail: the shadow build runs with the user's real HOME (run() via _clean_env), so model-written code can reach ~/.config/sampo/secrets.env; the tests path is isolated, the build path is not; file a capture for a fresh HOME in run() [tree 1a93bd215ca8] (2026-11-29T02:42:26Z)
- (audit edge) `Read skip paths in run() (no timeout/nice, no worktree, server busy), _clear_tests, lane_tests restore, claude_grade None path and review() cap; ran the Record class` → fail: the skip and restore paths read correctly, but the three red Record tests are the rollup edge cases (ungraded row, 27b/8b split, empty shadow text) [tree 1a93bd215ca8] (2026-11-29T02:42:27Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_local_shadow 2>&1 | tail -80` → exit 0 · Ran 0 tests in 16.6s (0 jobs, 16 at a time; slowest: ; cpu 15.8 s); 57 more green in the cache / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:43:52Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_local_shadow 2>&1 | tail -80` → exit 0 · Ran 0 tests in 16.6s (0 jobs, 16 at a time; slowest: ; cpu 15.8 s); 57 more green in the cache / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:43:52Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_local_shadow test_cost test_site_sections test_site_build 2>&1 | grep -v "^ *ok$" | tail -120` → exit 0 · Ran 282 tests in 37.7s (125 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 13s, CardsPage 13s, Built 13s; cpu 88.0 s; waited 25 s of 38 s wall for a slot (65%), 302 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:44:32Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_local_shadow test_cost test_site_sections test_site_build 2>&1 | grep -v "^ *ok$" | tail -120` → exit 0 · Ran 282 tests in 37.7s (125 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 13s, CardsPage 13s, Built 13s; cpu 88.0 s; waited 25 s of 38 s wall for a slot (65%), 302 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:44:32Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 57 tests in 15.6s (10 jobs, 16 at a time; slowest: ShadowRun 0s, GradeTrust 0s, Launch 0s; cpu 2.7 s; waited 14 s of 16 s wall for a slot (90%), 90 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:46:33Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Record` → exit 0 · Ran 13 tests in 1.6s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.2 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:46:35Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.3 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:46:38Z)
- (ac 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 22.6s (2 jobs, 16 at a time; slowest: ProvingLayout 11s, ProvingData 0s; cpu 22.6 s; waited 11 s of 23 s wall for a slot (47%), 21 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:47:01Z)
- (ac 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 6 tests in 1.3s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.1 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:47:04Z)
- (ac 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 17.5s (1 jobs, 16 at a time; slowest: ProvingLayout 10s; cpu 21.1 s; waited 6 s of 18 s wall for a slot (34%), 6 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:47:22Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow test_cost test_site_sections test_site_build` → exit 0 · Ran 282 tests in 53.3s (62 jobs, 16 at a time; slowest: CardsExport.test_the_cli_exports_the_store_and_an_empty_store_says_so 16s, CardsPage 14s, Built 13s; cpu 75.5 s; waited 48 s of 53 s wall for a slot (90%), 394 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:48:22Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 57 tests in 42.0s (10 jobs, 16 at a time; slowest: GradeTrust 0s, Record 0s, Launch 0s; cpu 3.2 s; waited 40 s of 42 s wall for a slot (96%), 248 s summed over jobs) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:49:05Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 6.2s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.3 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:49:12Z)
- (step 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 14.6s (2 jobs, 16 at a time; slowest: ProvingLayout 11s, ProvingData 0s; cpu 22.6 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:49:28Z)
- (step 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 6 tests in 1.4s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.2 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:49:30Z)
- (step 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 12.1s (1 jobs, 16 at a time; slowest: ProvingLayout 11s; cpu 21.4 s) / OK [ran] [tree b25f1d0add47] [world c30dcdb9a4] (2026-11-29T10:49:43Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 600 python3 plugin/tests/run.py test_local_shadow 2>&1 | tail -60` → ✗ exit 1 · Ran 65 tests in 29.1s (11 jobs, 16 at a time; slowest: ShadowSeed 0s, Launch 0s, ShadowRun 0s; cpu 3.1 s; waited 27 s of 29 s wall for a slot (92%), 151 s summed over jobs) / FAILED (3 classes: test_local_shadow.ShadowSeed, test_local_shadow.Record, test_local_shadow.ShadowRun) [ran] [tree b6d1c9c49bed] [world c30dcdb9a4] (2026-11-29T10:58:02Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 600 python3 plugin/tests/run.py test_local_shadow 2>&1 | tail -40` → ✗ exit 1 · Ran 65 tests in 8.6s (11 jobs, 16 at a time; slowest: ShadowRun 0s, GradeTrust 0s, ShadowLeftovers 0s; cpu 2.8 s; waited 7 s of 9 s wall for a slot (77%), 55 s summed over jobs) / FAILED (1 classes: test_local_shadow.ShadowRun) [ran] [tree 13f8315f0756] [world c30dcdb9a4] (2026-11-29T10:58:31Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 65 tests in 80.6s (11 jobs, 16 at a time; slowest: Launch 0s, ShadowReview 0s, GradeTrust 0s; cpu 19.8 s; waited 61 s of 81 s wall for a slot (76%), 351 s summed over jobs) / OK [ran] [tree 39d0ffc46d93] [world c30dcdb9a4] (2026-11-29T11:02:20Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Record` → exit 0 · Ran 15 tests in 2.2s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.2 s) / OK [ran] [tree 39d0ffc46d93] [world c30dcdb9a4] (2026-11-29T11:02:25Z)
- (step 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 11.9s (2 jobs, 16 at a time; slowest: ProvingLayout 10s, ProvingData 0s; cpu 24.0 s; waited 10 s of 12 s wall for a slot (87%), 10 s summed over jobs) / OK [ran] [tree 39d0ffc46d93] [world c30dcdb9a4] (2026-11-29T11:02:38Z)
- (step 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 7 tests in 1.4s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.2 s) / OK [ran] [tree 39d0ffc46d93] [world c30dcdb9a4] (2026-11-29T11:02:40Z)
- (step 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 16 at a time; slowest: ProvingLayout 11s; cpu 24.1 s) / OK [ran] [tree 39d0ffc46d93] [world c30dcdb9a4] (2026-11-29T11:02:53Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 1.4s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.2 s) / OK [ran] [tree 570b47bdccaf] [world c30dcdb9a4] (2026-11-29T11:16:12Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 28 tests in 12.0s (4 jobs, 16 at a time; slowest: ShadowRun 0s, GradeTrust 0s, ShadowReview 0s; cpu 11.9 s); 37 more green in the cache / OK [ran] [tree 570b47bdccaf] [world c30dcdb9a4] (2026-11-29T11:16:25Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 65 tests in 2.4s (11 jobs, 16 at a time; slowest: ShadowRun 0s, Launch 0s, ShadowReview 0s; cpu 2.6 s) / OK [ran] [tree 570b47bdccaf] [world c30dcdb9a4] (2026-11-29T11:16:31Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow -k Record` → exit 0 · Ran 15 tests in 1.5s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.2 s) / OK [ran] [tree 570b47bdccaf] [world c30dcdb9a4] (2026-11-29T11:16:33Z)
- (ac 5) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_build -k Proving 2>&1 | grep -A12 "^FAIL:\|^ERROR:" | head -30` → ✗ exit 1 · Ran 8 tests in 0.021s / FAILED (failures=2) [ran] [tree 1db54588b13c] [world c30dcdb9a4] (2026-11-29T11:19:58Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 65 tests in 2.9s (11 jobs, 16 at a time; slowest: ShadowReview 0s, Launch 0s, GradeTrust 0s; cpu 2.6 s; left free slots to others: a priority run 1 s of 3 s wall) / OK [ran] [tree 5beef7b0ff17] [world c30dcdb9a4] (2026-11-29T11:20:27Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_local_shadow -k Record` → exit 0 · Ran 15 tests in 1.5s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.3 s) / OK [ran] [tree 5beef7b0ff17] [world c30dcdb9a4] (2026-11-29T11:20:30Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.2 s) / OK [ran] [tree 5beef7b0ff17] [world c30dcdb9a4] (2026-11-29T11:20:32Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 7.6s (2 jobs, 16 at a time; slowest: ProvingLayout 7s, ProvingData 0s; cpu 34.8 s) / OK [ran] [tree 5beef7b0ff17] [world c30dcdb9a4] (2026-11-29T11:20:40Z)
- (step 5) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 8 tests in 0.9s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 0.8 s) / OK [ran] [tree 5beef7b0ff17] [world c30dcdb9a4] (2026-11-29T11:20:42Z)
- (step 6) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 7.7s (1 jobs, 16 at a time; slowest: ProvingLayout 7s; cpu 34.4 s) / OK [ran] [tree 5beef7b0ff17] [world c30dcdb9a4] (2026-11-29T11:20:50Z)
- (audit intent) `fresh-eyes reviewer pass (sampo:fm-reviewer) on the audit brief, plus code reading` → Two findings fixed: small-n class at 100% named as trailing (site/build.py, test added); the landed count reads the lane_landed record, not a finish (cost.py, test added). Trails and the matches line now read one verdict. [tree 5beef7b0ff17] (2026-11-29T11:21:11Z)
- (audit edge) `fresh-eyes reviewer pass plus code reading of the ledger reads` → landed now reads the whole ledger (ledger_events), not a 50000-line tail, matching the Claude-side outs. WatchProbe passes a real Project. No test for a >50000-line ledger (fixture too large); read by code. [tree 5beef7b0ff17] (2026-11-29T11:21:11Z)
- (audit adversary) `fresh-eyes reviewer pass on the untrusted-input and destructive-sink paths (_drop, _rm_at, _kill_group, _reap_group, _run_named, killsafe pid checks)` → No new untrusted-input path or destructive sink found. Not the /security-review skill. The end-to-end shadow run is not proven on this machine (no local model server); the seeded child state and env are covered by unit tests only. [tree 5beef7b0ff17] (2026-11-29T11:21:12Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_localruns` → exit 0 · Ran 81 tests in 15.6s (25 jobs, 16 at a time; slowest: Escalate 3s, LocalFirst 3s, EscalateBrief 2s; cpu 18.0 s; waited 14 s of 16 s wall for a slot (87%), 148 s summed over jobs; left free slots to others: a priority run 6 s of 16 s wall) / OK [ran] [tree 5beef7b0ff17] [world c30dcdb9a4] (2026-11-29T11:22:00Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_localruns -k BuilderParityLanded` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: BuilderParityLanded 0s; cpu 1.3 s) / OK [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:22:17Z)
- (step 6) `sampo shot file://~/.cache/claude-ops/site-T-7026/index.html#prove-h --width 1280,390 --scheme both --out ~/.cache/claude-ops/prove-both-T-7026` → exit 0 · no poster: the page held still / note: still loading after 30 s; taken as it stood [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:25:53Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 2 tests in 16.9s (1 jobs, 16 at a time; slowest: WatchProbe 0s; cpu 16.2 s); 63 more green in the cache / OK [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:26:48Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Record` → exit 0 · Ran 15 tests in 1.4s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.2 s) / OK [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:26:48Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.2 s) / OK [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:26:48Z)
- (ac 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 10.9s (2 jobs, 16 at a time; slowest: ProvingLayout 10s, ProvingData 0s; cpu 23.0 s; waited 10 s of 11 s wall for a slot (87%), 10 s summed over jobs) / OK [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:26:48Z)
- (ac 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 8 tests in 1.4s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.2 s) / OK [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:26:48Z)
- (ac 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 10.9s (1 jobs, 16 at a time; slowest: ProvingLayout 10s; cpu 22.9 s) / OK [ran] [tree 330b9b09b933] [world c30dcdb9a4] (2026-11-29T11:26:48Z)
- (audit intent) `fresh-eyes reviewer pass (sampo:fm-reviewer) on the brief, two important findings and one nit fixed test-first, uncached gates on the final code: test_local_shadow 65 OK, -k Record 15 OK, test_cost 165 OK (-k LocalParity 8 OK), test_localruns 81 OK, test_site_build -k Proving 8 OK, test_site_sections -k Proving 4 OK, test_site_sections -k ProvingLayout 1 OK; real surface: built the site and shot the benchmarks anchor at 1280 and 390 px, both schemes, rendered cleanly. The end-to-end shadow run is NOT proven on this machine (no local model server); seeded child state and env are covered by unit tests only.` → trails read the matches verdict (pooled rate under 1); a 2-build class at 100% is no longer named as trailing; the landed count reads lane_landed, not a finish [tree 330b9b09b933] (2026-11-29T11:26:48Z)
- (audit edge) `fresh-eyes reviewer pass (sampo:fm-reviewer) on the brief, two important findings and one nit fixed test-first, uncached gates on the final code: test_local_shadow 65 OK, -k Record 15 OK, test_cost 165 OK (-k LocalParity 8 OK), test_localruns 81 OK, test_site_build -k Proving 8 OK, test_site_sections -k Proving 4 OK, test_site_sections -k ProvingLayout 1 OK; real surface: built the site and shot the benchmarks anchor at 1280 and 390 px, both schemes, rendered cleanly. The end-to-end shadow run is NOT proven on this machine (no local model server); seeded child state and env are covered by unit tests only.` → landed reads the whole ledger, matching the Claude-side outs; WatchProbe uses a real Project [tree 330b9b09b933] (2026-11-29T11:26:48Z)
- (audit adversary) `fresh-eyes reviewer pass (sampo:fm-reviewer) on the brief, two important findings and one nit fixed test-first, uncached gates on the final code: test_local_shadow 65 OK, -k Record 15 OK, test_cost 165 OK (-k LocalParity 8 OK), test_localruns 81 OK, test_site_build -k Proving 8 OK, test_site_sections -k Proving 4 OK, test_site_sections -k ProvingLayout 1 OK; real surface: built the site and shot the benchmarks anchor at 1280 and 390 px, both schemes, rendered cleanly. The end-to-end shadow run is NOT proven on this machine (no local model server); seeded child state and env are covered by unit tests only.` → no new untrusted-input path or destructive sink found by the reviewer pass (not the security-review skill) [tree 330b9b09b933] (2026-11-29T11:26:48Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 16 at a time; slowest: ; cpu 11.0 s); 65 more green in the cache / OK [ran] [tree 6cec8ee6a9b3947243583d013f4cf4e3328f39a7] [world c30dcdb9a4] (2026-11-29T11:34:59Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Record` → exit 0 · Ran 15 tests in 1.6s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.3 s) / OK [ran] [tree 6cec8ee6a9b3947243583d013f4cf4e3328f39a7] [world c30dcdb9a4] (2026-11-29T11:34:59Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.3 s) / OK [ran] [tree 6cec8ee6a9b3947243583d013f4cf4e3328f39a7] [world c30dcdb9a4] (2026-11-29T11:34:59Z)
- (ac 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 10.9s (2 jobs, 16 at a time; slowest: ProvingLayout 10s, ProvingData 0s; cpu 23.1 s) / OK [ran] [tree 6cec8ee6a9b3947243583d013f4cf4e3328f39a7] [world c30dcdb9a4] (2026-11-29T11:34:59Z)
- (ac 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 8 tests in 1.4s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.2 s) / OK [ran] [tree 6cec8ee6a9b3947243583d013f4cf4e3328f39a7] [world c30dcdb9a4] (2026-11-29T11:34:59Z)
- (ac 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 11.4s (1 jobs, 16 at a time; slowest: ProvingLayout 10s; cpu 22.1 s) / OK [ran] [tree 6cec8ee6a9b3947243583d013f4cf4e3328f39a7] [world c30dcdb9a4] (2026-11-29T11:34:59Z)
- (audit intent) `fm audit run (findings deferred to T-8021)` → ok [tree 6cec8ee6a9b3] (2026-11-29T12:17:18Z)
- (audit adversary) `fm audit run (findings deferred to T-8021)` → ok [tree 6cec8ee6a9b3] (2026-11-29T12:17:19Z)
- (audit edge) `fm audit run (findings deferred to T-8021)` → ok [tree 6cec8ee6a9b3] (2026-11-29T12:17:19Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 19 tests in 20.2s (1 jobs, 16 at a time; slowest: ShadowRun 0s; cpu 18.1 s); 51 more green in the cache / OK [ran] [tree 496862111e43] [world c30dcdb9a4] (2026-11-29T18:17:20Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 74 tests in 17.1s (12 jobs, 16 at a time; slowest: ShadowRun 0s, Launch 0s, Record 0s; cpu 18.0 s) / OK [ran] [tree 2fc4dbdd22f3] [world c30dcdb9a4] (2026-11-29T18:20:05Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 11.7 s); 74 more green in the cache / OK [ran] [tree 2fc4dbdd22f3] [world c30dcdb9a4] (2026-11-29T18:21:37Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.3 s) / OK [ran] [tree 2fc4dbdd22f3] [world c30dcdb9a4] (2026-11-29T18:21:47Z)
- (ac 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 15.2s (2 jobs, 16 at a time; slowest: ProvingLayout 14s, ProvingData 0s; cpu 18.8 s) / OK [ran] [tree 2fc4dbdd22f3] [world c30dcdb9a4] (2026-11-29T18:22:03Z)
- (ac 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.2 s) / OK [ran] [tree 2fc4dbdd22f3] [world c30dcdb9a4] (2026-11-29T18:22:08Z)
- (ac 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 14.4s (1 jobs, 16 at a time; slowest: ProvingLayout 13s; cpu 20.5 s) / OK [ran] [tree 2fc4dbdd22f3] [world c30dcdb9a4] (2026-11-29T18:22:26Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 15.1s (0 jobs, 16 at a time; slowest: ; cpu 12.1 s); 74 more green in the cache / OK [ran] [tree 2fc4dbdd22f3ec9d7d4f21b75c3cc0cdb8061244] [world c30dcdb9a4] (2026-11-29T18:27:25Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Record` → exit 0 · Ran 15 tests in 2.7s (1 jobs, 16 at a time; slowest: Record 0s; cpu 1.4 s) / OK [ran] [tree 2fc4dbdd22f3ec9d7d4f21b75c3cc0cdb8061244] [world c30dcdb9a4] (2026-11-29T18:27:25Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k LocalParity` → exit 0 · Ran 8 tests in 2.9s (1 jobs, 16 at a time; slowest: LocalParity 0s; cpu 1.4 s) / OK [ran] [tree 2fc4dbdd22f3ec9d7d4f21b75c3cc0cdb8061244] [world c30dcdb9a4] (2026-11-29T18:27:25Z)
- (ac 4) `python3 plugin/tests/run.py test_site_sections -k Proving` → exit 0 · Ran 4 tests in 23.9s (2 jobs, 16 at a time; slowest: ProvingLayout 14s, ProvingData 0s; cpu 20.7 s; waited 8 s of 24 s wall for a slot (33%), 14 s summed over jobs) / OK [ran] [tree 2fc4dbdd22f3ec9d7d4f21b75c3cc0cdb8061244] [world c30dcdb9a4] (2026-11-29T18:27:25Z)
- (ac 5) `python3 plugin/tests/run.py test_site_build -k Proving` → exit 0 · Ran 8 tests in 3.3s (1 jobs, 16 at a time; slowest: ProvingBuild 0s; cpu 1.3 s) / OK [ran] [tree 2fc4dbdd22f3ec9d7d4f21b75c3cc0cdb8061244] [world c30dcdb9a4] (2026-11-29T18:27:25Z)
- (ac 6) `python3 plugin/tests/run.py test_site_sections -k ProvingLayout` → exit 0 · Ran 1 tests in 19.5s (1 jobs, 16 at a time; slowest: ProvingLayout 17s; cpu 15.4 s) / OK [ran] [tree 2fc4dbdd22f3ec9d7d4f21b75c3cc0cdb8061244] [world c30dcdb9a4] (2026-11-29T18:27:25Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 81 tests in 44.0s (12 jobs, 14 at a time; slowest: ShadowSkip 1s, Hostile 1s, ShadowRun 0s; cpu 13.3 s; waited 29 s of 44 s wall for a slot (67%), 165 s summed over jobs; left free slots to others: a priority run 2 s of 44 s wall) / OK [ran] [tree 81dfb0efb82c] [world c30dcdb9a4] (2026-12-01T18:37:20Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 81 tests in 105.9s (12 jobs, 14 at a time; slowest: ShadowSkip 2s, Hostile 1s, ShadowRun 0s; cpu 14.7 s; waited 90 s of 106 s wall for a slot (85%), 378 s summed over jobs; left free slots to others: a priority run 2 s of 106 s wall) / OK [ran] [tree 851656b5050d] [world c30dcdb9a4] (2026-12-01T18:43:16Z)
- (step 6) `python3 plugin/tests/run.py test_site_build` → exit 0 · Ran 1 tests in 19.3s (1 jobs, 14 at a time; slowest: TitleCard 1s; cpu 10.5 s); 37 more green in the cache / OK [ran] [tree 212441054109] [world c30dcdb9a4] (2026-12-02T01:10:48Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow` → exit 0 · Ran 0 tests in 15.9s (0 jobs, 14 at a time; slowest: ; cpu 11.0 s); 83 more green in the cache / OK [ran] [tree 212441054109] [world c30dcdb9a4] (2026-12-02T01:11:09Z)
- (step 6) `python3 site/build.py` → exit 0 · built ~/.claude/foreman/.claude/worktrees/agent-a85c13e6528560f2a/_site: landing page + 29 feature pages [ran] [tree 212441054109] [world c30dcdb9a4] (2026-12-02T01:11:13Z)
## Log
- 2026-11-27T00:06:17Z created
- 2026-11-27T00:06:22Z set priority=urgent
- 2026-11-27T00:07:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7026.builder.md
- 2026-11-27T00:08:37Z focused
- 2026-11-27T00:08:37Z predicted from its closes: 27 min, 1 attempt(s)
- 2026-11-27T00:08:42Z focused
- 2026-11-27T00:18:41Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (the fix session made no commit (it changed nothing): Step 5 has no recorded verification evidence, and I can't record it from here. I have no Bash tool, so I can't run `sampo task evidence T-7026 --step 5`, and nothing
- 2026-11-27T00:25:27Z follow-ups settled: f-d6b2f6da x
- 2026-11-27T01:10:57Z lane pilot: reviewed at 1c271a7721c1, changes needed: waiting for the builder's next commit
- 2026-11-27T04:18:32Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-27T04:22:18Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T04:35:11Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T04:56:54Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T04:59:36Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T07:19:45Z step 6: benchmark tracks used class bar, the site header's sticky bar; renamed to prove-track (screenshots showed every track painted as a header); '1 runs' pluralised via _count; ruled out: data (fills were 0 because bars were restyled, values right)
- 2026-11-27T07:42:55Z merged worktree-agent-a1fb0f4100bba58aa in merge train
- 2026-11-27T07:43:07Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 01d6fab9eac8
- 2026-11-27T08:04:29Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 0ff814682343
- 2026-11-27T09:13:37Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 3e9d8f90820f
- 2026-11-27T10:05:06Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 120cc110d689
- 2026-11-27T12:19:55Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 e4ef49da996b
- 2026-11-27T15:02:30Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 d6b21033a7a3
- 2026-11-27T21:06:50Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 592b6514ccfe
- 2026-11-28T03:10:24Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 49b607c7c20b
- 2026-11-28T09:35:56Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562 9282281729b8
- 2026-11-28T13:17:59Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562c d47c19a5c16c
- 2026-11-28T14:17:46Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562c 33d5ad23c5d6
- 2026-11-28T16:50:03Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562c f154969c294f
- 2026-11-28T17:56:11Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562c 3cab5188a4ed
- 2026-11-28T22:01:36Z land: close refused: T-7026 not finished, nothing ran: 3 things missing; docs impact missing: --docs "<docs updated | none: why>"; lesson missing: --lesson "<what the next similar task should know>" (or "none: <why>"); T-7026 touches what the user looks at (site/build.py, site/style.css) and has only `python3 plugin/tests/run.py test_local_shadow`, `python3 plugin/tests/run.py test_local_shadow -k Record`, `python3 p… @ e991df8b595c 66d392562c 5c08a89e8aef
- 2026-11-29T00:16:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1fb0f4100bba58aa
- 2026-11-29T02:42:19Z lesson: a rollup that counts only graded rows needs fixtures that set graded; an ungraded fixture is silently excluded, so assert the counted number, not only the absence of errors
- 2026-11-29T02:42:20Z scope: scope globs are empty (scope: []); the 17 merged files are this feature's own (shadow, cost, localruns, lanepilot, site, tests, MASTER.md, docs/map)
- 2026-11-29T10:42:47Z planning pass: scope plugin/lib/sampo/shadow.py, plugin/lib/sampo/localruns.py, site/stats.py, site/build.py, site/data/stats.json, plugin/tests/test_local_shadow.py
- 2026-11-29T10:42:49Z lane: ~/.claude/foreman.lanes/T-7026 on foreman/T-7026
- 2026-11-29T10:42:50Z focused
- 2026-11-29T10:42:57Z rewind: the working files (tree b25f1d0add47) are back to before the proof of step(s) 1, 2, 3, 4, 5, 6: reopened, their proofs kept as rewound
- 2026-11-29T10:43:03Z focused
- 2026-11-29T11:15:39Z scope widened: plugin/lib/sampo/cost.py (builder_parity_rows passes the lane_landed set) and plugin/tests/test_cost.py (LocalParity) for the review fix: landed is the train's lane_landed record, not a finish
- 2026-11-29T11:22:25Z scope: plugin/tests/test_localruns.py (BuilderParityLanded: landed is the lane_landed record, for the localruns.builder_parity rule)
- 2026-11-29T11:27:04Z done
- 2026-11-29T11:27:16Z committed b7c7c32051 (9 files)
- 2026-11-29T11:34:15Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T11:45:14Z blocked: the lane pilot asked for changes (intent, adversary, edge after 1 fix round) and nothing took them up; open findings: (intent): MEDIUM site/build.py:390 The user asked for a scoreboard per model (landed, reworked, failed, by cause) on the live page, but proving_html renders only per-arm / +5 more findings (sampo task show T-7026); the pilot's findings: changes needed: intent, adversary, edge after (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-11-29T13:15:45Z left out of a merge train: its merge turns the repo-shape classes red (test_private_sink_inventory.PrivateSinkInventory)
- 2026-11-29T13:18:17Z land: parked: its merge turns the repo-shape classes red (test_private_sink_inventory.PrivateSinkInventory)
- 2026-11-29T18:14:45Z builder stopped: lane ~/.claude/foreman.lanes/T-7026 removed, work kept on foreman/T-7026 (forced: capped lane taken back after T-8072)
- 2026-11-29T18:14:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7026.builder.md
- 2026-11-29T18:15:32Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a85c13e6528560f2a: its start point is now this checkout's (was 5512f1aac); work done in the other is not in this diff
- 2026-11-29T18:15:32Z focused
- 2026-11-29T18:15:41Z focused
- 2026-11-29T18:31:05Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (the fix session edited a git-ignored file (ANDON.md): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T19:22:36Z blocked: the lane pilot asked for changes (intent, adversary, edge after 1 fix round) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-7026 fix round 1, M shadows need lanes.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-01T17:58:37Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-01T18:28:53Z focused
- 2026-12-01T18:43:29Z fix round done at bcc15b092d: all 8 pilot findings addressed (5 fixed test-first, M andon moot by call-path trace, 2 LOW scope notes decided, read-jail captured T-9634); reviewer MEDIUM on /slots cap fixed; test_local_shadow 81 OK, test_site_build 38 OK, site/build.py ok
- 2026-12-02T01:05:33Z hypothesis confirmed: new probe test raised NameError (no import time) → server closed → RemoteDisconnected → absent; fixed with the import; probe branches: TimeoutError→busy, OSError→absent, HTTPError 404→absent, slots timeout→busy
- 2026-12-02T11:12:14Z blocked: T-7026 stopped a third time (stalled 15+ min) after 2 recoveries: attempt 1 at 2026-12-01T18:28:13Z (?); attempt 2 at 2026-12-02T00:30:48Z (?)
- 2026-12-03T13:42:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a85c13e6528560f2a (branch foreman/T-7026, worktree-agent-a85c13e6528560f2a kept: not merged)
- 2026-12-03T13:42:16Z unblocked
## Follow-ups captured
- [x] FIX: an Agent-tool builder's leases are held under the lead's session id, so they outlive the builder and refuse the same task's pilot fix round (T-7026 2026-11-27: 15 leases, pilot session denied test_local_shadow.py); release a task's leases … (f-d6b2f6da folded) — whole text: audits/T-7026.finding-d6b2f6da.md
- [ ] FIX: T-7026's builder brief is 156927 characters, over the 150000 cap, so lane resume refuses it: its 'Speed (T-6168)' section alone is 129242 characters although T-8158 (done) meant builder briefs not to carry whole files. Cap each brief secti… (f-2a8e8671 folded) — whole text: audits/T-7026.finding-2a8e8671.md
- [ ] FEATURE: T-7026 follow-up: a shadow build runs the local model's code and tests unsandboxed (absolute paths reach ~/.ssh; only HOME and XDG are redirected, shadow.py _home_env). Run the shadow's tests under an OS sandbox (bwrap or unshare) when ava… (f-c2eec833 folded) — whole text: audits/T-7026.finding-c2eec833.md
- [ ] FEATURE: T-7026 follow-up: sampo cost --local-parity scans the whole ledger twice (builder_parity_rows, cost.py:2303-2313). Measure it on a large ledger first, then bound the window if it is slow. (f-8c8588ad folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6610 [FEATURE L, dropped, 15 steps] Batch: Local lane: Smith on a local model (the…; Jeff classifies every capture: one deci…; Local models do real queue w…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: Returned S lanes get a niced local-model shadow build graded against Claude, and cost and the landing page show the local-vs-Claude parity (T-7026).
TITLE: Local models build real lanes in shadow, parity record, and the site shows the results (T-7026)
LESSON: A rollup that counts only graded rows needs fixtures that set the graded field; a fixture without it is silently excluded, so the test must assert the count, not only that nothing errored.
NUMBERS: none: no before/after metric applies; the parity rates are runtime measurements of local builds, not a change metric.
DOCS: MASTER.md (shadow line) and docs/map/files-lib-4.md (shadow.py entry)
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/localruns.py, plugin/lib/sampo/shadow.py, plugin/tests/test_local_shadow.py, site/build.py, site/data/stats.json, site/stats.py; re-ground the plan against them before editing
## Measurements
none: no before/after metric applies; the parity rates are runtime measurements of local builds, not a change metric.
## Lessons
- The landing is the train's lane_landed record, not a finish: a finish is recorded per attempt, so reading finishes as landings counted lanes that never landed. Read the record the train writes.
## Plan gaps
- failed first: step 2 T-3117/T-4168: shadow local build after an S lane returns (sampo code --task ID --lane in a throwaw…
## Files touched
- plugin/tests/test_local_shadow.py
- plugin/lib/sampo/shadow.py
- site/build.py
- plugin/tests/test_site_build.py
- plugin/lib/sampo/localruns.py
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
- plugin/tests/test_localruns.py
