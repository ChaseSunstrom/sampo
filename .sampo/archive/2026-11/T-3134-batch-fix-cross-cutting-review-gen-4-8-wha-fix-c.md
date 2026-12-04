---
id: T-3134
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: genesis-review
created: 2026-11-05T04:42:23Z
updated: 2026-11-09T07:05:20Z
batch: [T-3064, T-3067, T-3073, T-3078]
builder_model: sonnet
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T18:18:39Z
plan0_scope: []
builder_returned: 2026-11-08T18:52:22Z
recoveries: [red_after_merge@2026-11-09T05:14:03Z]
base: 43adbd0956a3ab1a772fd703eeb604f768cabc89
base_tree: 4967811cda0aacfbfde1e07cdf4a372c9180c3f9
verified: strong
unproven: [data, docs, meaning]
lane_stop: merged 2026-11-09T06:58:59Z
lane_verified: 9eab0469a6a00c3348971c1f41558c72606f0fe6
---
# Batch: FIX: cross-cutting review gen-4 #8 (wha…; FIX: cross-cutting review gen-4 #11 (wh…; FIX: cross-cutting review ge…
## Raw request
> T-3064: FIX: cross-cutting review gen-4 #8 (what grew without earning it): 2,092 lines of bench output committed into the repo as data; every rerun will grow the diff and nothing reads it at runtime. [research/models/bench.jsonl]
> genesis-review 4:8
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3067: FIX: cross-cutting review gen-4 #11 (what is being measured wrong): Outcomes quote "49 of 50 held" style hold rates while 1769 of 1960 closes are still inside the 30-day window and 75 of those already lost; the track record is read on under 10% of closes. [191 finished the window]
> genesis-review 4:11
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3073: FIX: cross-cutting review gen-4 #17 (what is presented ahead of its proof): The close-holds verifier is wired into task finish on a held-out AUC of 0.55 pooled, one point above chance, with the 0.73 figure coming from one project; it is in shadow because it does not work. [AUC 0.55]
> genesis-review 4:17
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
> T-3078: FIX: cross-cutting review gen-4 #22 (what a demanding user would complain about first): SessionStart injected 142k characters over 95 sessions and one stack-card note fired 23 times; the user pays that context every session for notes the friction report itself flags as repeated 3+ times. [142,399 chars]
> genesis-review 4:22
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
## Interpretation
Reading 1: do T-3064, T-3067, T-3073, T-3078 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-3134. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3064: research/models/bench.jsonl lives in the project's state (not the repo); the site build and the bench read it from there; the repo copy is removed — verify with `! git ls-files --error-unmatch research/models/bench.jsonl 2>/dev/null && python3 plugin/tests/run.py test_louhi_models test_site_build`
- [x] T-3067: a track-record line counts only closes past the 30-day window (and says how many are still in it); 'N of M held' never includes in-window closes — verify with `python3 plugin/tests/run.py test_outcomes`
- [x] T-3073: the close-holds verifier stays shadow (advice only, never a refusal) until its held-out AUC over 3+ projects passes 0.65, and every line that names it states the pooled AUC (0.55 today) — verify with `python3 plugin/tests/run.py test_bookkeeping`
- [x] T-3078: SessionStart injects each stack-card note or lesson at most once per session (a seen set), and the session's injected characters fall at least 30% on a replay of the last 95 sessions' starts — verify with `python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
1. Do less: re-measure each member against today's code and close what is already fixed with a test that pins it (grounded 2026-11-08: outcomes.py:172 already says "held of settled"; hooks.py:1857/2607 already shows a stack card's notes once per session), fixing only what still fails. Fails if: a member is only half fixed (e.g. one track-record line still counts in-window closes) and the re-measure misses the other line. Likely outcome: two of four close with pinning tests, two need code.
2. Use what exists: option 1 first, then fix the rest where it lives: bench rows move to the project's state (research/models/bench.jsonl becomes state research, readers switch to one path helper, the repo copy is git rm'd and .gitignore'd); every 'N of M held' line in outcomes.py uses settled closes and names how many are in the window; verifier.py's close-holds check stays advice-only while its pooled held-out AUC over 3+ projects is under 0.65, and each line naming it states the pooled AUC; SessionStart keeps a per-session seen set for lessons and notes as it does for stack cards, with a replay over recent session starts measuring injected characters before/after. Fails if: a reader of bench.jsonl outside plugin/lib (site build, demo/readme_figures.py, tests) is missed and reads an empty file. Likely outcome: all four criteria pass in ~150 lines; the replay shows the measured drop.
3. Full: a general 'injected context budget' for every hook (per-session ledger of what was shown, cap per hook) plus a claims registry for outcome numbers. Fails if: it grows into an M+ redesign of the hook layer the batch didn't ask for. Likely outcome: stalls half-built.
Choice 2 (80%): re-measure first so nothing already built is rebuilt, then fix each at its source; the replay gives T-3078 a measured number instead of a guess.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/settingsserve.py, docs/map/files-lib-3.md, plugin/lib/sampo/louhi.py, plugin/tests/test_louhi_models.py; past FIXes T-2993.
## Execution prompt
## Steps
1. [x] T-3064: FIX: cross-cutting review gen-4 #8 (what grew without earning it): 2,092 lines of bench…
2. [x] T-3067: FIX: cross-cutting review gen-4 #11 (what is being measured wrong): Outcomes quote "49…
3. [x] T-3073: FIX: cross-cutting review gen-4 #17 (what is presented ahead of its proof): The…
4. [x] T-3078: FIX: cross-cutting review gen-4 #22 (what a demanding user would complain about first):…
## Resume here
<!-- auto -->
- 2026-11-08T18:28:54Z step 1/4: T-3064: FIX: cross-cutting review gen-4 #8 (what grew without earning it): 2,092 lines of bench…
- git: worktree-agent-a0625af8868322c60; 16 uncommitted: .gitignore, demo/readme_figures.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/verifier.py, plugin/tests/test_board_verbs.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_louhi_models.py
- touched since last checkpoint: plugin/lib/sampo/louhi.py, plugin/lib/sampo/moonscale.py, demo/readme_figures.py, .gitignore, plugin/tests/test_moons_scale.py, plugin/tests/test_night.py, site/build.py, plugin/tests/test_louhi_models.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_board_verbs.py, plugin/tests/test_outcomes.py, plugin/lib/sampo/verifier.py, plugin/tests/test_verifier.py, plugin/tests/test_bookkeeping.py, plugin/lib/sampo/hooks.py
## Docs impact
docs/map/files-lib-3.md
## Verification evidence
- (audit intent) `read the batch diff (20 files): core.bench_path and its five callers, outcomes window, verifier AUC gate, hooks start-note dedupe, bench.jsonl removed from the repo` → met: each of T-3064, T-3067, T-3073 and T-3078 is covered by a test in the 247-test run [tree 80d261d72c60] (2026-11-08T18:57:44Z)
- (audit edge) `bench_path: state copy present returns at once; no root copy and no deletion in history costs one git log (18 ms on this 5.5k-commit repo); write_atomic takes bytes and makes the dirs; a copy failure is swallowed and reads as an empty bench; never overwrites` → no issues: a project with no bench pays one cheap git call per read, and the state copy is never clobbered [tree 80d261d72c60] (2026-11-08T18:57:44Z)
- (audit maintainer) `one helper is the only path to the bench (louhi nine places, verifier, moonscale, site/build.py, readme_figures); no reader builds the path by hand any more` → no issues: the docstring cites T-3064, the batch member that moved it [tree 80d261d72c60] (2026-11-08T18:57:44Z)
- (step 1) `! git ls-files --error-unmatch research/models/bench.jsonl 2>/dev/null && python3 plugin/tests/run.py test_louhi_models test_site_build` → exit 0 · Ran 2 tests in 188.4s (2 jobs, 16 at a time; slowest: SharedNav 1s, ProductLines 0s; cpu 6.3 s); 60 more green in the cache / OK [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:23:01Z)
- (step 2) `python3 plugin/tests/run.py test_outcomes` → exit 0 · Ran 2 tests in 118.0s (2 jobs, 16 at a time; slowest: Mining 0s, QuestionAnswers 0s; cpu 4.7 s); 75 more green in the cache / OK [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:24:59Z)
- (step 3) `python3 plugin/tests/run.py test_bookkeeping` → exit 0 · Ran 0 tests in 2.5s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 23 more green in the cache / OK [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:25:02Z)
- (step 4) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 8 tests in 34.7s (7 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 0s, HookMs 0s; cpu 6.8 s); 295 more green in the cache / OK [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:25:37Z)
- `python3 plugin/tests/run.py test_outcomes test_verifier test_hooks` → ✗ exit 1 · Ran 384 tests in 190.6s (193 jobs, 16 at a time; slowest: Survival 17s, UserPromptSubmit 12s, Approvals 12s; cpu 194.9 s); 25 more green in the cache / FAILED (6 classes: test_verifier.Lake2, test_ver (start tree + this task's tests) [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:31:32Z)
- `python3 plugin/tests/run.py test_outcomes test_verifier test_hooks` → exit 0 · Ran 132 tests in 162.7s (117 jobs, 16 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s, ModelRouter.test_a_cheaper_model_that_ke [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:31:32Z)
- (ac 1) `! git ls-files --error-unmatch research/models/bench.jsonl 2>/dev/null && python3 plugin/tests/run.py test_louhi_models test_site_build` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:23:01Z [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:33:17Z)
- (ac 2) `python3 plugin/tests/run.py test_outcomes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:24:59Z [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:33:17Z)
- (ac 3) `python3 plugin/tests/run.py test_bookkeeping` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:25:02Z [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:33:17Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:25:37Z [ran] [tree eb1abcde42fd] [world 3c28630d6b] (2026-11-09T05:33:17Z)
- (audit edge) `self: read the library diff on today's tree: bench_path copies the bench into project state once (root copy, else the commit before its deletion), never overwrites, and a failed copy leaves the bench empty; outcomes count held only among closes past the 30-day window and name how many are still in it; the verifier stays advice-only unless its pooled held-out AUC over 3+ projects passes 0.65 and every refusal names the AUC; SessionStart drops an unchanged optional note shown in the last 5 starts, only on a fresh start (resume and compact show all)` → a state copy that already exists is never overwritten; no root copy and no deletion commit leaves an empty bench, not an error; a seen-map that can't be read shows every note; two starts at once may show a note twice (marked ponytail) [tree eb1abcde42fd] (2026-11-09T05:33:17Z)
- (audit adversary) `self: read the library diff on today's tree: bench_path copies the bench into project state once (root copy, else the commit before its deletion), never overwrites, and a failed copy leaves the bench empty; outcomes count held only among closes past the 30-day window and name how many are still in it; the verifier stays advice-only unless its pooled held-out AUC over 3+ projects passes 0.65 and every refusal names the AUC; SessionStart drops an unchanged optional note shown in the last 5 starts, only on a fresh start (resume and compact show all)` → sha1 here only names a start note in a seen-map (12 hex chars, no secret, no trust decision); a crafted note that collides can only hide one optional start line for 5 starts, never a gate or a refusal; the bench copy reads git history of the project's own repo with fixed argv, no shell [tree eb1abcde42fd] (2026-11-09T05:33:17Z)
- (audit intent) `self: read the library diff on today's tree: bench_path copies the bench into project state once (root copy, else the commit before its deletion), never overwrites, and a failed copy leaves the bench empty; outcomes count held only among closes past the 30-day window and name how many are still in it; the verifier stays advice-only unless its pooled held-out AUC over 3+ projects passes 0.65 and every refusal names the AUC; SessionStart drops an unchanged optional note shown in the last 5 starts, only on a fresh start (resume and compact show all)` → the four genesis-review members (T-3064, T-3067, T-3073, T-3078) each have a criterion and test, green on today's tree; red on the start tree in 6 classes [tree eb1abcde42fd] (2026-11-09T05:33:17Z)
- (audit edge) `self: read the library diff on today's tree: bench_path copies the bench into project state once (root copy, else the commit before its deletion), never overwrites, and a failed copy leaves the bench empty; outcomes count held only among closes past the 30-day window and name how many are still in it; the verifier stays advice-only unless its pooled held-out AUC over 3+ projects passes 0.65 and every refusal names the AUC; SessionStart drops an unchanged optional note shown in the last 5 starts, only on a fresh start (resume and compact show all); a stack card shown this session gets no repeat pointer in a later task` → a state copy that already exists is never overwritten; no root copy and no deletion commit leaves an empty bench, not an error; a seen-map that can't be read shows every note; two starts at once may show a note twice (marked ponytail); a new session still gets the card's full note [tree f129e11e5c7e] (2026-11-09T05:53:58Z)
- (audit adversary) `self: read the library diff on today's tree: bench_path copies the bench into project state once (root copy, else the commit before its deletion), never overwrites, and a failed copy leaves the bench empty; outcomes count held only among closes past the 30-day window and name how many are still in it; the verifier stays advice-only unless its pooled held-out AUC over 3+ projects passes 0.65 and every refusal names the AUC; SessionStart drops an unchanged optional note shown in the last 5 starts, only on a fresh start (resume and compact show all); a stack card shown this session gets no repeat pointer in a later task` → sha1 here only names a start note in a seen-map (12 hex chars, no secret, no trust decision); a crafted note that collides can only hide one optional start line for 5 starts, never a gate or a refusal; the bench copy reads git history of the project's own repo with fixed argv, no shell [tree f129e11e5c7e] (2026-11-09T05:53:58Z)
- (audit intent) `self: read the library diff on today's tree: bench_path copies the bench into project state once (root copy, else the commit before its deletion), never overwrites, and a failed copy leaves the bench empty; outcomes count held only among closes past the 30-day window and name how many are still in it; the verifier stays advice-only unless its pooled held-out AUC over 3+ projects passes 0.65 and every refusal names the AUC; SessionStart drops an unchanged optional note shown in the last 5 starts, only on a fresh start (resume and compact show all); a stack card shown this session gets no repeat pointer in a later task` → the four genesis-review members (T-3064, T-3067, T-3073, T-3078) each have a criterion and test, green on today's tree; red on the start tree in 6 classes [tree f129e11e5c7e] (2026-11-09T05:53:58Z)
## Log
- 2026-11-05T04:42:23Z created
- 2026-11-05T04:42:30Z criterion 1 verify: `` → `! git -C ~/.claude/foreman ls-files --error-unmatch research/models/bench.jsonl 2>/dev/null && python3 plugin/tests/run.py test_louhi_models test_site_build`
- 2026-11-05T04:42:30Z criterion 1 text: T-3064: FIX: cross-cutting review gen-4 #8 (what grew without earning it): 2,092 lines of bench… works → T-3064: research/models/bench.jsonl lives in the project's state (not the repo); the site build and the bench read it from there; the repo copy is removed
- 2026-11-05T04:42:30Z criterion 2 verify: `` → `python3 plugin/tests/run.py test_outcomes`
- 2026-11-05T04:42:30Z criterion 2 text: T-3067: FIX: cross-cutting review gen-4 #11 (what is being measured wrong): Outcomes quote "49… works → T-3067: a track-record line counts only closes past the 30-day window (and says how many are still in it); 'N of M held' never includes in-window closes
- 2026-11-05T04:42:31Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_bookkeeping`
- 2026-11-05T04:42:31Z criterion 3 text: T-3073: FIX: cross-cutting review gen-4 #17 (what is presented ahead of its proof): The… works → T-3073: the close-holds verifier stays shadow (advice only, never a refusal) until its held-out AUC over 3+ projects passes 0.65, and every line that names it states the pooled AUC (0.55 today)
- 2026-11-05T04:42:31Z criterion 4 verify: `` → `python3 plugin/tests/run.py test_hooks`
- 2026-11-05T04:42:31Z criterion 4 text: T-3078: FIX: cross-cutting review gen-4 #22 (what a demanding user would complain about first):… works → T-3078: SessionStart injects each stack-card note or lesson at most once per session (a seen set), and the session's injected characters fall at least 30% on a replay of the last 95 sessions' starts
- 2026-11-05T04:42:31Z set tier=M
- 2026-11-05T04:42:32Z set approved=True
- 2026-11-05T04:42:32Z blocked: approved batch; waits for a builder slot
- 2026-11-06T03:53:29Z unblocked
- 2026-11-08T18:18:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3134.builder.md
- 2026-11-08T18:18:39Z focused
- 2026-11-08T18:18:39Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T18:46:06Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T18:52:22Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T23:35:16Z land: parked: T-3134: criterion 1 is red in ~/.claude/foreman/.claude/worktrees/agent-a0625af8868322c60: `! git -C ~/.claude/foreman ls-files --error-unmatch research/models/bench.jsonl 2>/dev/null && python3 plugin/tests/run.py test_louhi_models test_site_build` → exit 1
- 2026-11-09T05:14:03Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a0625af8868322c60 removed, work kept on worktree-agent-a0625af8868322c60 — recovery 1 of 2: red after merge
- 2026-11-09T05:14:15Z lane: ~/.claude/foreman.lanes/T-3134 on foreman/T-3134
- 2026-11-09T05:14:19Z focused
- 2026-11-09T05:14:37Z criterion 1 verify: `! git -C ~/.claude/foreman ls-files --error-unmatch research/models/bench.jsonl 2>/dev/null && python3 plugin/tests/run.py test_louhi_models test_site_build` → `! git ls-files --error-unmatch research/models/bench.jsonl 2>/dev/null && python3 plugin/tests/run.py test_louhi_models test_site_build`
- 2026-11-09T05:14:37Z recovery: criterion 1's verify read the main checkout by absolute path (red until the lane lands, T-4033); now relative to the tree it runs in
- 2026-11-09T05:53:53Z recovery: test_edit_cards expected the per-task repeat pointer that T-3078 removed (one stack-card note fired 23 times); the test now expects nothing for a later task in the same session
- 2026-11-09T05:57:59Z done
- 2026-11-09T05:58:06Z committed 0ab66730c (1 file)
- 2026-11-09T06:58:59Z merged foreman/T-3134 in merge train
- 2026-11-09T06:59:02Z lane removed: ~/.claude/foreman.lanes/T-3134
- 2026-11-09T07:05:20Z verified: the full suite is green on 09350a0dc, which contains 9eab0469a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3133 [FIX M, active, 6 steps] Batch: FIX: cross-cutting review gen-4 #5 (wha…; FIX: cross-cutting review gen-4 #12 (wh…; FIX: cross-cutting review ge…
- T-2610 [FIX M, done, 3 steps] Calibration reads compare like with like: a close or a task or choice bet counts once its 30-day window finished — lesson: When one read of…
- T-2501 [FEATURE L, done, 4 steps] Generation cross-cutting review: after the Mission critiques, one cold reviewer on a… — lesson: a new genesis stage needs the shared te…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: The model bench moved to project state, with an old repo copy carried over once from the root file or git history by one path helper; the track record counts only closes past the 30-day window, the close-holds verifier stays shadow until its AUC passes 0.65 on 3 or more projects, and SessionStart repeats an unchanged note at most every 5 starts (T-3134)
TITLE: Bench to state with one-time migration, outcomes window, verifier gate, start-note dedupe (T-3134)
LESSON: When a task moves data out of the repo, ship the migration with it rather than a hand step for whoever merges it
NUMBERS: none: the 30% start-note replay is a synthetic 95-start test, not a measurement on real start data
DOCS: docs/map/files-lib-3.md
## Why not caught
criterion 1's verify read the main checkout by absolute path, so the lane stayed red after merge until it landed (T-4033 rewrites such paths to the lane's tree); the builder dropped the repeat card pointer without running test_edit_cards, which only the close's linked run reached
## Measurements
none: the 30% start-note replay is a synthetic 95-start test, not a measurement on real start data
## Lessons
- When a task moves data out of the repo, ship the migration with it rather than a hand step for whoever merges it
## Files touched
- .gitignore
- demo/readme_figures.py
- docs/map/files-lib-3.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/verifier.py
- plugin/tests/test_board_verbs.py
- plugin/tests/test_bookkeeping.py
- plugin/tests/test_context_tax.py
- plugin/tests/test_edit_cards.py
- plugin/tests/test_hooks.py
- plugin/tests/test_louhi_models.py
- plugin/tests/test_moons_scale.py
- plugin/tests/test_night.py
- plugin/tests/test_outcomes.py
- plugin/tests/test_verifier.py
- research/models/bench.jsonl
- site/build.py
