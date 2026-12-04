---
id: T-5499
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-11-29T07:03:36Z
builder_model: haiku
base: 1bf0703d1545c4d0b81cd4b15fe10d1e99ff70e5
base_tree: aaa47a933b2b5ee8ed397ca42d47fd797522de59
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T01:07:54Z
plan0_scope: []
builder_returned: 2026-11-22T02:19:40Z
reviewed_tip: 094a1d29bbe6a46b71fc13835919958edff712d2
accepted_at: 1795314046.8
lane_stop: merged 2026-11-22T02:28:16Z
verified: strong
unproven: [docs, perf-typed]
---
# The test cache counts each undecorated def as its own unit, not part of its module's…
## Raw request
> PERF: the test cache counts each undecorated def as its own unit, not part of its module's body (measured on 300 commits: module edits that rerun every importer drop from 56% to 35%); a module that reads its own globals(), dir() or vars() keeps its defs in the body
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): in plugin/tests/run.py units(), a plain module-level function (no decorator, defaults all constants, a name bound nowhere else in the module and not a builtin) becomes its own unit with its signature, so adding, removing or re-signing one no longer moves the module's '' key that reruns every class that imported the module. Methods stay in their class's body (an added override changes what a call resolves to). A module whose code calls globals(), dir() or vars() keeps every def in its body. Reading 2 (ruled out): strip docstrings: measured on 300 commits, it changes nothing (56% either way).
## Assumptions (confidence)
## Acceptance criteria
- [x] an added plain function, a removed one and a re-signed one move only their own unit, not the module's '' key; a decorated def, a def shadowing an import or builtin, a non-constant default, a method, and any def in a module calling globals()/dir()/vars() still move '' — verify with `python3 plugin/tests/run.py test_run_cache`
- [x] measured on the last 300 commits with the ops churn script's rule, module edits that move '' fall from 56% toward 35% (the number recorded in Measurements) — verify with `python3 plugin/tests/run.py test_run_cache`
## Non-goals
## Approach (options → choice → why)
1) use what exists: units() already splits bodies; move the qualifying defs' headers out of the rest hash into their own unit — likely outcome: 56% → about 35% of module edits stop rerunning every importer. 2) track which module globals each class reads at run time — fails if: sys.monitoring gives no global-read event, so it needs a costly trace. 3) do less: keep the module key as is — fails if: every new helper in lanes.py or cli.py reruns the whole suite, the cost the user named. Choice 1 (85%): exact, cheap, and the 1 in 10 resample plus the daily uncached verify catch a missed edge. Accepted gap: a test module that imports a removed name without calling it is not rerun by the cache.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-1.md, plugin/tests/test_run.py, plugin/tests/test_run_cache.py, plugin/tests/test_run_lend.py, plugin/tests/test_slot_priority.py; past FIXes T-5386.
## Execution prompt
## Steps
1. [x] test first: extend test_run_cache's moved() table (the new-function row and the def g → g2 row move only their own unit; the shadowing, decorator, default-call, method and globals() rows still move '')
2. [x] units() in plugin/tests/run.py: qualifying module-level defs hash their header (args, returns) into their own unit and leave the rest hash; update its docstring and the T-3603 lines in docs/map
## Resume here
<!-- auto -->
- 2026-11-22T02:16:54Z steps 2/2 done
- git: worktree-agent-ac1fdb204586542d4; 3 uncommitted: plugin/tests/run.py, plugin/tests/test_run_cache.py, research/T-5499-units-churn.py
## Docs impact
docs/map/ops-1.md (test cache line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 78 tests in 8.2s (7 jobs, 16 at a time; slowest: Recorder 4s, Coverage 3s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 2s; cpu 13.9 s) / OK [ran] [tree 665b71c19a08] [world c30dcdb9a4] (2026-11-22T01:10:40Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 78 tests in 8.2s (7 jobs, 16 at a time; slowest: Recorder 4s, Coverage 3s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 2s; cpu 13.9 s) / OK [ran] [tree 665b71c19a08] [world c30dcdb9a4] (2026-11-22T01:10:40Z)
- (step 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 78 tests in 8.2s (7 jobs, 16 at a time; slowest: Recorder 4s, Coverage 3s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 2s; cpu 13.9 s) / OK [ran] [tree 665b71c19a08] [world c30dcdb9a4] (2026-11-22T01:10:40Z)
- (step 1) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 34 tests in 38.6s (5 jobs, 16 at a time; slowest: Recorder 10s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 4s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 2s; cpu 16.8 s; waited 18 s of 39 s wall for a slot (46%), 58 s summed over jobs); 44 more green in the cache / OK [ran] [tree a2ca940fe67d] [world c30dcdb9a4] (2026-11-22T01:24:26Z)
- (step 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 0 tests in 6.0s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 78 more green in the cache / OK [ran] [tree a2ca940fe67d] [world c30dcdb9a4] (2026-11-22T01:24:37Z)
- (step 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 79 tests in 32.2s (5 jobs, 16 at a time; slowest: Coverage 6s, Recorder 6s, EndToEnd 4s; cpu 19.8 s; waited 22 s of 32 s wall for a slot (67%), 53 s summed over jobs; left free slots to others: a priority run 10 s of 32 s wall) / OK [ran] [tree c4d60880960d] [world c30dcdb9a4] (2026-11-22T01:59:08Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 51 tests in 9.8s (27 jobs, 16 at a time; slowest: Recorder 5s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 2s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 2s; cpu 17.9 s); 28 more green in the cache / OK [ran] [tree c4d60880960d] [world c30dcdb9a4] (2026-11-22T02:18:01Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 51 tests in 9.8s (27 jobs, 16 at a time; slowest: Recorder 5s, EndToEnd.test_a_change_reruns_the_classes_that_read_it 2s, EndToEnd.test_an_edited_function_reruns_the_classes_that_ran_it_and_no_other 2s; cpu 17.9 s); 28 more green in the cache / OK [ran] [tree c4d60880960d] [world c30dcdb9a4] (2026-11-22T02:18:01Z)
- (audit intent) `sampo:fm-reviewer (Sonnet) + lead read of 094a1d29b` → per-function cache units; importer reruns 56% → 41% of 300 commits, the gap attributed by ablation [tree c4d60880960d] (2026-11-22T02:20:45Z)
- (audit edge) `sampo:fm-reviewer + builder tests` → unittest hooks, non-constant annotations, main-guard else stay in the module body, each a table row [tree c4d60880960d] (2026-11-22T02:20:46Z)
- (audit adversary) `sampo:fm-reviewer + lead` → a stale green needs a def reached by a dynamic name (getattr on sys.modules, globals/vars/dir, mock.patch of a never-run def, star imports): globals/vars/dir keep the module whole, the rest are documented gaps backed by the 1-in-10 rerun and the daily uncached verify; the exec() is the existing test runner's, its input is the repo's own files [tree c4d60880960d] (2026-11-22T02:20:46Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 22 tests in 5.8s (1 jobs, 16 at a time; slowest: Main 2s; cpu 5.4 s); 57 more green in the cache / OK [ran] [tree e7294dd2585d] [world c30dcdb9a4] (2026-11-22T02:31:04Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 22 tests in 5.8s (1 jobs, 16 at a time; slowest: Main 2s; cpu 5.4 s); 57 more green in the cache / OK [ran] [tree e7294dd2585d] [world c30dcdb9a4] (2026-11-22T02:31:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 094a1d29b)` → as recorded before the merge, after lane tip 094a1d29b [tree e7294dd2585d] (2026-11-22T02:31:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 094a1d29b)` → as recorded before the merge, after lane tip 094a1d29b [tree e7294dd2585d] (2026-11-22T02:31:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 094a1d29b)` → as recorded before the merge, after lane tip 094a1d29b [tree e7294dd2585d] (2026-11-22T02:31:04Z)
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:07:06Z planned: it has criteria and steps
- 2026-11-22T01:07:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5499.builder.md
- 2026-11-22T01:07:54Z focused
- 2026-11-22T01:07:54Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T01:38:00Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T02:18:01Z Measured 300 commits (research/T-5499-units-churn.py): '' moved in 56% before, 41% after, 37% with no exclusion at all (methods still in class body). The 41 vs the ops script's 35: the constant-default rule costs 2 points (39% without it), the globals()/dir()/vars() rule costs 2 (39% without it); annotation, bound-elsewhere, used-at-import and builtin rules cost 0; the last 2 points (37 vs 35) are methods kept in their class body. units() on the biggest changed file (11731 lines): 332.6 ms before, 392.1 ms after.
- 2026-11-22T02:19:40Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T02:28:16Z merged worktree-agent-ac1fdb204586542d4 in merge train
- 2026-11-22T02:31:08Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:31:12Z done
- 2026-11-22T02:31:18Z committed 539de6231 (1 file)
- 2026-11-22T02:31:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac1fdb204586542d4
- 2026-11-29T07:03:36Z not reverted: test_design_lint.Site, test_docs.PluginFiles, test_guard.DataPythonAfter, test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on 0aa5e6250's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- research direction: Built 2026-11-08 (T-3839) from every message the user has typed on this machine (496, 2026-10-04 to 2026-11-08; about
- T-5449 [FEATURE M, done, 1 steps] Restart or continue the Claude sessions (this one, kith, JARVIS's) at a good stopping… — lesson: /effort saves its level as the user de…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
- the similar finished task took 1 steps
- start here (files T-5449 touched): .claude/settings.local.json
## Close fields
CHANGELOG: The test cache counts a plain module-level function as its own unit, not part of its module's body, so adding, removing or re-signing one no longer reruns every class that imported the module (module edits that moved the shared key fell from 56% to 41% of 300 commits) (T-5499).
TITLE: The test cache counts a plain module-level def as its own unit, not part of its module's body (T-5499)
LESSON: A cache key that mixes a name and signature with the body makes every importer depend on what only a caller can see; split the signature into its own unit, and keep in the shared key whatever can see a name without calling it (shadowing, globals(), use at import).
NUMBERS: module edits that rerun every importer: 56% → 41% (300 commits, 508 module files; start-tree vs new units()); the ops script's looser rule gives 35%
DOCS: docs/map/ops-1.md (test cache line)
## Measurements
module edits that rerun every importer: 56% → 41% (300 commits, 508 module files; start-tree vs new units()); the ops script's looser rule gives 35%
## Lessons
- A cache key that mixes a name and signature with the body makes every importer depend on what only a caller can see; split the signature into its own unit, and keep in the shared key whatever can see a name without calling it (shadowing, globals(), use at import).
## Files touched
- plugin/tests/test_run_cache.py
- plugin/tests/run.py
- .fm-scratch/churn.py
- docs/map/ops-1.md
- research/T-5499-units-churn.py
