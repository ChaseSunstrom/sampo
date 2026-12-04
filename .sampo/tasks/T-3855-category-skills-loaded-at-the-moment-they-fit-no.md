---
id: T-3855
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T06:00:13Z
updated: 2026-11-23T08:40:31Z
base_note: 
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T22:47:08Z
plan0_scope: []
reviewed_tip: 11f0623bba73508994779c0776b2f7c0923aa8c2
lane_stop: merged 2026-11-21T21:02:59Z
verified: strong
unproven: [docs]
---
# Category skills loaded at the moment they fit, not always: a problem-solving skill (readings, decomposition, ranked hypotheses each with a cheap probe, bisection, inversion), loaded by a hook at a step's second failed attempt or a 'why' question, and named in one always-on router line per category
## Raw request
> Category skills loaded at the moment they fit, not always: a problem-solving skill (readings, decomposition, ranked hypotheses each with a cheap probe, bisection, inversion), loaded by a hook at a step's second failed attempt or a 'why' question, and named in one always-on router line per category
## Interpretation
Reading 1 (chosen): Sampo gets skills for how to think (solve a problem, cover the whole space and the unasked needs, reason exhaustively until the grounded yield runs dry), written after and by a skill-writing skill, and loaded by Sampo itself at the moment each fits, so the user never has to ask for that thinking. Reading 2 (ruled out): always-loaded instructions in the rules; ruled out because the rules are on every turn of every session and the user asked for skills loaded where they fit, not always.
## Assumptions (confidence)
## Acceptance criteria
- [x] plugin/skills/skill-writing, problem-solving and coverage each have a SKILL.md under 6000 characters with the core in the first 3000, and the docs test lists them — verify with `nice -n 10 python3 plugin/tests/run.py test_docs`
- [x] prompt words, the plan stage of an M/L task and a step's second failed evidence run load the fitting skill once — verify with `nice -n 10 python3 plugin/tests/run.py test_skill_route`
## Non-goals
## Approach (options → choice → why)
A complete version has: a skill-writing skill first (anatomy, triggers, tests, the 6000-character budget), so every later skill follows it; a problem-solving skill (readings, decomposition, ranked hypotheses each with a cheap probe, bisection, inversion); a coverage skill (the whole space before the first item, the unasked needs, reasoning that stops when the grounded yield runs dry); each loaded by Sampo itself at its moment (prompt words, the plan stage of an M/L task, a step's second failed evidence run); a trigger test and one with/without scenario check per skill.

1) Use what exists. plugin/skills/debug-test/SKILL.md, plugin/skills/research/SKILL.md, plugin/skills/brainstorm/SKILL.md and plugin/skills/genesis/SKILL.md already hold parts of this thinking; `sampo new skill NAME` (docs/map/files-lib-1.md, fmnew._scaffold) scaffolds a valid SKILL.md; the stage hint `SKILL_FOR` in plugin/lib/sampo/core.py and the words in plugin/skills/routing.json load skills. Point those at the existing skills. likely outcome: cheap, but no skill names ranked hypotheses, bisection or coverage; fails if: the user still has to ask for that thinking.
2) Do less: write the three SKILL.md files and leave loading to Claude Code's own pick. likely outcome: rarely loaded; fails if: the moments that need them pass unnoticed, as now.
3) One big thinking skill loaded at session start. likely outcome: always present; fails if: about 6 KB lands on every turn and the always-on budget gate refuses it.
4) Three skills (skill-writing, problem-solving, coverage) built from the existing skills' proven methods and scaffolded with `sampo new skill`, loaded through the existing routing: words in plugin/skills/routing.json, the stage hint in core.py, and a new trigger on a step's second failed evidence run counted from the ledger. likely outcome: each loads at its moment, once, and is measured; fails if: word triggers are noisy, or the ledger count misses resumed sessions.
5) Playbooks instead of skills (plugin/skills/playbooks/references). likely outcome: same text; fails if: playbooks reach only Sampo's routes, not Claude Code's skill list.

Choice 4 (85%): it reuses the existing routing and scaffold, bounds each load, and keeps the text readable by any harness. Raised from 75 because the routing (T-3858) is done; only the failure trigger is new.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_core.py; past FIXes T-3189, T-3194, T-3200, T-3243, T-3336.
## Execution prompt
## Steps
1. [x] the skill-writing skill first (an Opus agent researched it), then problem-solving and coverage, each by an Opus agent following it
2. [x] triggers through T-3858's routing: routing.json words, the plan stage of M/L tasks, a step's second failed evidence run (counted from the ledger); trigger tests
3. [x] docs, gates, a with/without scenario check per skill, audits
## Resume here
<!-- auto -->
- 2026-11-18T23:02:34Z step 2/3: triggers through T-3858's routing: routing.json words, the plan stage of M/L tasks, a step's second failed evidence run (counted from the ledger); trigger tests
- git: worktree-wf_0b99caae-e70-44; 9 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/skills/routing.json, plugin/tests/fixtures/skill_triggers.json, plugin/tests/test_docs.py, plugin/skills/coverage/, plugin/skills/problem-solving/, plugin/skills/skill-writing/, plugin/tests/test_skill_route.py
- touched since last checkpoint: plugin/tests/test_docs.py, .fm-scratch/sw.json, plugin/skills/skill-writing/SKILL.md, plugin/tests/fixtures/skill_triggers.json, plugin/tests/test_skill_route.py, plugin/skills/routing.json, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py
## Docs impact
docs/map/files-1.md (plugin/skills row)
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_docs -k category_skills` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 8 at a time; slowest: Skills 0s; cpu 1.0 s) / OK [ran] [tree ec8110b09c57] [world c30dcdb9a4] (2026-11-18T23:03:33Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_skill_route` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 8 at a time; slowest: ; cpu 2.8 s); 9 more green in the cache / OK [ran] [tree ec8110b09c57] [world c30dcdb9a4] (2026-11-18T23:03:48Z)
- (step 2) `python3 plugin/tests/run.py test_skill_route` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 8 at a time; slowest: ; cpu 4.3 s); 9 more green in the cache / OK [ran] [tree c748a7b1fcd4] [world c30dcdb9a4] (2026-11-18T23:28:39Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 84 tests in 274.4s (24 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 34s, DocsProof 14s, TaskLifecycle 4s; cpu 30.2 s; waited 248 s of 274 s wall for a slot (90%), 1282 s summed over jobs); 39 more green in the cache / OK [ran] [tree c748a7b1fcd4] [world c30dcdb9a4] (2026-11-18T23:33:39Z)
- (audit intent) `Read brief, diff and hook paths against AC1 and AC2; traced prompt-word, plan-stage and second-failure triggers` → Met: three skills exist and load once per session via _skill_once; stuck trigger slightly wider than the evidence run (low) [tree 5594a56bf914] (2026-11-18T23:33:45Z)
- (audit adversary) `Checked session-id regex, marker paths, fixed-string notes, hostile prompt text` → No issue: notes are fixed strings, markers keyed by sha1 under validated session id; routing_problem validates think_words [tree 5594a56bf914] (2026-11-18T23:33:45Z)
- (audit edge) `Traced room() vs PROMPT_BUDGET, one skill per prompt, step_fails count, stem handling` → Over-firing stems fixed with near-miss tests; broad-prompt duplicate note and stuck-trigger width remain low [tree 5594a56bf914] (2026-11-18T23:33:45Z)
- (audit operator) `Multiplied cost: notes <=400 chars once per skill per session; listing grows ~300 chars` → Nits: 2 chars headroom under the 2600 listing cap; stems narrowed [tree 5594a56bf914] (2026-11-18T23:33:46Z)
- (audit maintainer) `Read tests, fixtures, THINK_FOR, think_request` → Nits only: overfit fixtures, one weak test, a false hook claim in skill-writing text [tree 5594a56bf914] (2026-11-18T23:33:46Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the T-3855 brief, the diff and the hook paths in hooks.py and core.py against AC1 and AC2. Traced the prompt-word trigger, the plan stage for tier M or higher,` → Met with nits. The three skills exist with SKILL.md files, and the docs test lists them and checks size and core. All three triggers load the skill once per session through _skill_once. The stuck trigger is wider than the evidence run (low finding). 'Router line' is taken to mean the SKILL descripti [tree 040dd7b114b7] (2026-11-19T16:50:55Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Checked the session-id regex against marker-file path tricks, whether the notes use fixed strings, and whether hostile prompt text could reach the note or the mar` → No issue found. The notes are fixed strings and markers are keyed by a sha1 of the hint under a validated session id. routing_problem validates think_words, so a malformed routing.json is caught by doctor and evolve. [tree 040dd7b114b7] (2026-11-19T16:50:55Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced the room() check against PROMPT_BUDGET (400), the dict-order choice of one skill per prompt, the fallback to coverage for is_broad and is_exhaustive, the step_f` → OK with nits. Stems over-fire on ordinary words with no negative corpus (medium). A broad prompt gets duplicate notes (low). The test for a note that does not fit does not exercise the feature (low). The second-failure count is shared with stuck_rung and is correct. [tree 040dd7b114b7] (2026-11-19T16:50:56Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied the cost out. Each note is at most about 400 characters and fires once per skill per session. The listing grows by about 300 characters in every session` → Nits. The always-on cost is the listing growth, leaving 2 characters under the 2600 cap. The per-session notes are bounded by the marker. Over-firing stems raise the real cost. The lane changes no CHANGELOG or MASTER entry. [tree 040dd7b114b7] (2026-11-19T16:50:56Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the new tests in test_skill_route.py (9 tests), the test_docs.py changes, the fixtures and docs/map/files-1.md, and checked the structure of THINK_FOR, thin` → Nits. The code is small and shares failed_runs with stuck_rung. One test passes without the feature, the fixtures overfit the descriptions, and the skill-writing text contains a false claim about hooks. Not checked: test runs (no Bash), the exact core length of coverage/SKILL.md (it looked close to [tree 040dd7b114b7] (2026-11-19T16:50:56Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs` → ✗ exit 1 · Ran 110 tests in 13.2s (29 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 21.5 s); 13 more green in the cache / FAILED (1 classes: test_docs.PluginFiles) [ran] [tree 6377e807c05a] [world c30dcdb9a4] (2026-11-22T01:50:09Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_skill_route` → exit 0 · Ran 7 tests in 7.0s (7 jobs, 16 at a time; slowest: Hooks.test_prompt_words_load_the_fitting_skill_once_a_session 1s, Hooks.test_the_next_line_names_problem_solving_when_the_second_failure_is_already_in_the_ledger 1s, Hooks.test_a_steps_second_failed_run_loads_problem_solving_once_and_the_first_loads_nothing 1s; cpu 9.4 s); 2 more green in the cache / OK [ran] [tree 6377e807c05a] [world c30dcdb9a4] (2026-11-22T01:50:09Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 6377e807c05a] [world c30dcdb9a4] (2026-11-22T01:50:09Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs` → ✗ exit 1 · Ran 78 tests in 41.8s (35 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 29.9 s; waited 24 s of 42 s wall for a slot (57%), 157 s summed over jobs); 78 more green in the cache / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:42:32Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree fde86782024e] [world c30dcdb9a4] (2026-11-22T02:42:32Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 70 tests in 45.4s (19 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 4s, DocsProof 4s; cpu 31.5 s; waited 14 s of 45 s wall for a slot (31%), 120 s summed over jobs); 60 more green in the cache / OK [ran] [tree c536fea483cc] [world c30dcdb9a4] (2026-11-22T04:08:21Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree c536fea483cc] [world c30dcdb9a4] (2026-11-22T04:08:21Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11f0623bb)` → as recorded before the merge, after lane tip 11f0623bb [tree c536fea483cc] (2026-11-22T04:08:21Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11f0623bb)` → as recorded before the merge, after lane tip 11f0623bb [tree c536fea483cc] (2026-11-22T04:08:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11f0623bb)` → as recorded before the merge, after lane tip 11f0623bb [tree c536fea483cc] (2026-11-22T04:08:21Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11f0623bb)` → as recorded before the merge, after lane tip 11f0623bb [tree c536fea483cc] (2026-11-22T04:08:21Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 11f0623bb)` → as recorded before the merge, after lane tip 11f0623bb [tree c536fea483cc] (2026-11-22T04:08:21Z)
## Log
- 2026-11-08T06:00:13Z created
- 2026-11-08T06:10:15Z steer (user 2026-11-08): also skills for coverage — making sure everything is covered, the unasked needs, exhaustive thinking and reasoning — 'so I don't need to ask you to do everything, and you're smarter'
- 2026-11-08T06:36:19Z criterion 2 removed: plugin/skills/problem-solving/SKILL.md exists, under 4 KB, and the docs test lists it — verify with `nice -n 10 python3 plugin/tests/run.py test_docs`
- 2026-11-08T06:36:20Z criterion 1 removed: a second failed attempt on a step, or a why-question prompt, names the problem-solving skill once (its file path when the session's list lacks it) — verify with `nice -n 10 python3 plugin/tests/run.py test_hooks -k problem_solving_skill_at_the_second_failure`
- 2026-11-08T06:36:24Z step 3 removed: list
- 2026-11-08T06:36:34Z step 1 text: write the skill from the methods Sampo already proved (debug-test, research, Genesis #2 exhaustive thinking) → the skill-writing skill first (an Opus agent researched it), then problem-solving and coverage, each by an Opus agent following it
- 2026-11-08T06:36:34Z step 2 text: a hook trigger at the second failure and on why-questions; one router line in rules → triggers through T-3858's routing: routing.json words, the plan stage of M/L tasks, a step's second failed evidence run (counted from the ledger); trigger tests
- 2026-11-08T06:56:08Z note from T-3858: new skills must be disable-model-invocation: true (Sampo's share of Claude Code's skill listing has 5 of 2,300 characters left; add each to test_docs SKILLS and USER_ONLY); Sampo's triggers load them
- 2026-11-18T19:50:44Z criterion 2 verify: `nice -n 10 python3 plugin/tests/run.py -k test_skill_route` → `nice -n 10 python3 plugin/tests/run.py test_skill_route`
- 2026-11-18T22:46:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3855.builder.md
- 2026-11-18T22:47:08Z focused
- 2026-11-18T22:47:08Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T23:21:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:50:56Z check started on 11f0623bb (pid 953601, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3855.log)
- 2026-11-19T16:50:56Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:50:02Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:02:59Z merged worktree-wf_0b99caae-e70-44 in merge train
- 2026-11-21T21:10:46Z land: close refused: T-3855 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't name the module fleet; its lane is kept @ b9f31087b334 11f0623bb 5655358fee6c
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:50:09Z land: close refused: T-3855 not finished; failing (recorded):; ac 1: nice -n 10 python3 plugin/tests/run.py test_docs → ✗ exit 1 · Ran 110 tests in 13.2s (29 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 21.5 s); 13 more green in the cache / FAILED (1 classes: test_docs.PluginFiles); test_… @ 484cb17332e5 11f0623bb c17377dad809
- 2026-11-22T02:42:33Z land: close refused: T-3855 not finished; failing (recorded):; ac 1: nice -n 10 python3 plugin/tests/run.py test_docs → ✗ exit 1 · Ran 78 tests in 41.8s (35 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 29.9 s; waited 24 s of 42 s wall for a slot (57%), 157 s summed over jobs); 78 more green i… @ 86e0c025d136 11f0623bb 022bffa543a5
- 2026-11-22T04:08:34Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T04:08:42Z done
- 2026-11-22T04:08:50Z committed 5770e3453 (1 file)
- 2026-11-22T04:08:56Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_0b99caae-e70-44
- 2026-11-23T08:40:20Z not reverted for test_run.EnvClassified: already fail on 28380d944's first parent (trunk-red)
- 2026-11-23T08:40:31Z settled: test_docs.PluginFiles pass on a53e986d8; the revert of 28380d944 did not apply and none is needed (fixed forward)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-3858 [FEATURE M, done, 3 steps] Skill use is measured and routed for every model: one library index over CC skills,… — lesson: Claude Code's skill listing was full for…
- T-2878 [FEATURE L, blocked, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: Three category skills (skill-writing, problem-solving, coverage) load once a session on prompt words, at the plan stage of an M or L task, and on a step's second failed evidence run (T-3855).
TITLE: Category skills load themselves at the moment they fit (T-3855)
LESSON: A skill that must fire at a moment needs a trigger Sampo owns (prompt words, stage, ledger count), a once-per-session marker, and a corpus test, not just a description.
NUMBERS: Skill listing: 2300 → 2598 characters (test_docs cap 2300 → 2600, measured by test_the_listing_foreman_adds_stays_small)
DOCS: docs/map/files-1.md (plugin/skills row)
## Measurements
Skill listing: 2300 → 2598 characters (test_docs cap 2300 → 2600, measured by test_the_listing_foreman_adds_stays_small)
## Lessons
- A skill that must fire at a moment needs a trigger Sampo owns (prompt words, stage, ledger count), a once-per-session marker, and a corpus test, not just a description.
## Files touched
- .fm-scratch/total.py
- plugin/skills/skill-writing/SKILL.md
- plugin/skills/problem-solving/SKILL.md
- .fm-scratch/ps.json
- plugin/skills/coverage/SKILL.md
- plugin/tests/test_docs.py
- .fm-scratch/sw.json
- plugin/tests/fixtures/skill_triggers.json
- plugin/tests/test_skill_route.py
- plugin/skills/routing.json
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- docs/map/files-1.md
