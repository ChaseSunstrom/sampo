---
id: T-5498
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-12-01T14:54:12Z
base_note: Calibration: this plan states Choice 60% where PERFORMANCE M closes (107) held on the first finish 95% of the time: 35 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T02:16:56Z
rival_split: true
builder_model: haiku
base: 6025fbd0b94813fc4dff5fc0a836fe69a42a1a61
base_tree: 554f1810a93dae15590a6fb6ad37df247626b596
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T02:19:04Z
plan0_scope: []
builder_returned: 2026-11-22T02:39:29Z
reviewed_tip: 958391542d173b4ed1d54a92b02aeeb643bd9e61
accepted_at: 1795315218.8
lane_stop: merged 2026-11-22T03:04:20Z
verified: ok
unproven: [perf-typed, typed]
---
# Builder briefs carry the code the builder needs (the functions to change, the nearest…
## Raw request
> PERF: builder briefs carry the code the builder needs (the functions to change, the nearest test to copy, the one narrow command to run while iterating) and reviewer briefs carry the diff and the touched functions, measured as turns and cache-read tokens per run before and after
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): add a '## Code to start from' section to builder_brief (lanes.py:2875-2964, built from the brief's scope files and steps, before contract() at :2965). It holds the signatures and bodies of the functions in the scope files that the Steps name, the nearest existing test (by name match in plugin/tests), and one narrow command. The reviewer side is in cli.py cmd_audit (:8269), which already writes the frozen diff to audits/ID.diff and gives the reviewer a path to read; add the touched functions inline to the head. Reading 2 (ruled out): measuring turns and cache-read tokens in this task. Only the section builders are built here; the before/after measure is a follow-up.
## Assumptions (confidence)
## Acceptance criteria
- [x] builder_brief output has a 'Code to start from' section containing the scope function's source, the nearest test path, and a narrow test command, and it stays under the cap — verify with `python3 plugin/tests/run.py test_lanes -k brief_carries_code`
- [x] sampo audit prep output names the touched functions with their bodies, within a cap — verify with `python3 plugin/tests/run.py test_audit -k prep_touched_functions`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add one helper code_context(p, b, base) in lanes.py next to cited_missing (:2895), which already resolves scope and cited files against the base. Use the stdlib ast module for .py and a regex fallback for other files. Cap each function and the whole section at a byte budget, because OWN_MAX warns that long briefs land worse (:3000-3006). Likely outcome: removes the Read/Grep turns that are about half of a builder's 80.
2) Reviewer: in cmd_audit after the diff, parse the diff hunks into (file, function) and append the function bodies up to a cap to the head. Likely outcome: fewer of the 13 Grep and 10 Read per review.
3) do less: only a 'narrow command' line from the first verify command and the nearest test file name. Fails if: builders still explore the functions.
4) Quote whole files. Fails if: the brief is huge and cache-read cost goes up.
Choice 1+2 as one task (60%): do the builder section first and the reviewer addition as the last step, with a byte cap so nothing grows without limit.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: write test_brief_carries_code in test_lanes.py (a temp project with a scope file and a task whose steps name a function) and test_prep_touched_functions in test_audit.py.
2. [x] Add code_context() and insert its section in builder_brief before the Standing rules.
3. [x] Add touched-function extraction to cmd_audit.
4. [x] the before/after over the next five builder runs is follow-up T-5526 (it needs runs after landing)
## Resume here
<!-- auto -->
- 2026-11-22T02:34:46Z step 4/4: Note a one-line before/after measure in the task log, taken from the next 5 builder runs.
- git: worktree-agent-af4a863512e4201af; 1 uncommitted: plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
## Docs impact
none: the brief section and the reviewer block describe themselves.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → ✗ exit 1 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 3.5 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 528f600070ff] [world c30dcdb9a4] (2026-11-22T02:21:58Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k prep_touched_functions` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.1 s) / FAILED (1 classes: test_audit.DesignLens) [ran] [tree 528f600070ff] [world c30dcdb9a4] (2026-11-22T02:22:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → ✗ exit 1 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree d284a9bc59cb] [world c30dcdb9a4] (2026-11-22T02:24:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / OK [ran] [tree de00dcec3048] [world c30dcdb9a4] (2026-11-22T02:24:48Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / OK [ran] [tree de00dcec3048] [world c30dcdb9a4] (2026-11-22T02:24:51Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k prep_touched_functions` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.8 s) / OK [ran] [tree 2080de3a2af7] [world c30dcdb9a4] (2026-11-22T02:25:33Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k prep_touched_functions` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.8 s) / OK [ran] [tree 2080de3a2af7] [world c30dcdb9a4] (2026-11-22T02:25:33Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k prep_touched_functions` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.6 s) / OK [ran] [tree 2080de3a2af7] [world c30dcdb9a4] (2026-11-22T02:25:39Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.1 s) / OK [ran] [tree 06b161d9bbca] [world c30dcdb9a4] (2026-11-22T02:29:35Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k prep_touched_functions` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.5 s) / OK [ran] [tree 06b161d9bbca] [world c30dcdb9a4] (2026-11-22T02:29:39Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief_code` → ✗ exit 1 · Ran 6 tests in 2.5s (6 jobs, 16 at a time; slowest: Lanes.test_brief_code_quotes_the_narrow_command_and_prints_only_a_python_runner 0s, Lanes.test_brief_code_holds_its_fence_and_strips_escape_bytes 0s, Lanes.test_brief_code_skips_credential_files_and_redacts_keys 0s; cpu 2.4 s) / FAILED (4 classes: test_lanes.Lanes.test_brief_code_reads_a_big_file_by_its_regex, test_lanes.Lanes.test_brief_code_redacts_a_key_before_it_is_cut, test_lanes.Lanes.test_brief_code_quotes_the_narrow_command_and_prints_only_a_python_runner, test_lanes.Lanes.test_brief_code_ranks_backticked_and_underscored_names_first) [ran] [tree 9f3e18bf5fb2] [world c30dcdb9a4] (2026-11-22T02:35:58Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 3e2f938e7b49] [world c30dcdb9a4] (2026-11-22T02:38:57Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 3e2f938e7b49] [world c30dcdb9a4] (2026-11-22T02:39:06Z)
- (step 3) `python3 plugin/tests/run.py test_audit -k prep_touched` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.6 s) / OK [ran] [tree 3e2f938e7b49] [world c30dcdb9a4] (2026-11-22T02:39:10Z)
- (step 1) `python3 plugin/tests/run.py test_lanes test_audit -k brief_code` → ✗ exit 1 · run.py: no test matches test_audit with -k brief_code [ran] [tree 3e2f938e7b49] [world c30dcdb9a4] (2026-11-22T02:39:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k brief_code` → exit 0 · Ran 6 tests in 4.8s (6 jobs, 16 at a time; slowest: Lanes.test_brief_code_quotes_the_narrow_command_and_prints_only_a_python_runner 1s, Lanes.test_brief_code_reads_a_big_file_by_its_regex 1s, Lanes.test_brief_code_ranks_backticked_and_underscored_names_first 1s; cpu 3.0 s) / OK [ran] [tree 3e2f938e7b49] [world c30dcdb9a4] (2026-11-22T02:40:00Z)
- (step 4) `follow-up T-5526 captured` → the measure needs five builder runs after landing; nothing to run here [tree 3e2f938e7b49] (2026-11-22T02:40:11Z)
- (audit intent) `sampo:fm-reviewer (Sonnet) + lead read of 958391542` → builder briefs carry the named functions, nearest test and a narrow command; the reviewer head carries touched bodies; both byte-capped [tree 3e2f938e7b49] (2026-11-22T02:40:17Z)
- (audit adversary) `sampo:fm-reviewer + lead spot-check of _body` → redaction now runs on the whole def before the cut (verified at lanes.py:2863), PEM-past-cap test; credential files skipped via the shared is_credential, tested; narrow command shlex-quoted; sections labelled repo text, data [tree 3e2f938e7b49] (2026-11-22T02:40:17Z)
- (audit edge) `sampo:fm-reviewer + builder tests` → oversize files read by regex (cli.py 810 KB now carried); touched_bodies stops when full; real-byte budget; non-ASCII paths via ls-tree -z [tree 3e2f938e7b49] (2026-11-22T02:40:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_carries_code` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 7c3a622cc966] [world c30dcdb9a4] (2026-11-22T03:04:48Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k prep_touched_functions` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: DesignLens 1s; cpu 1.6 s) / OK [ran] [tree 7c3a622cc966] [world c30dcdb9a4] (2026-11-22T03:04:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 958391542)` → as recorded before the merge, after lane tip 958391542 [tree 7c3a622cc966] (2026-11-22T03:04:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 958391542)` → as recorded before the merge, after lane tip 958391542 [tree 7c3a622cc966] (2026-11-22T03:04:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 958391542)` → as recorded before the merge, after lane tip 958391542 [tree 7c3a622cc966] (2026-11-22T03:04:48Z)
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:17:49Z set tier=M
- 2026-11-22T01:17:56Z planned: it has criteria and steps
- 2026-11-22T01:17:59Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/tests/test_audit.py
- 2026-11-22T02:18:31Z set priority=urgent
- 2026-11-22T02:18:31Z steer: urgent: the user's CPU ask 2026-11-21 ('100 subagents and not hit the 10% max')
- 2026-11-22T02:18:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5498.builder.md
- 2026-11-22T02:19:04Z focused
- 2026-11-22T02:19:04Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T02:30:34Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T02:36:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T02:39:29Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T02:39:47Z step 4 text: Note a one-line before/after measure in the task log, taken from the next 5 builder runs. → the before/after over the next five builder runs is follow-up T-5526 (it needs runs after landing)
- 2026-11-22T03:04:20Z merged worktree-agent-af4a863512e4201af in merge train
- 2026-11-22T03:05:00Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:05:05Z done
- 2026-11-22T03:05:13Z committed 5057c6f1f (1 file)
- 2026-11-22T03:05:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af4a863512e4201af
- 2026-12-01T14:54:12Z not reverted: test_cloned_config.ClonedConfig, test_code_loop_break.ForcedEdit, test_context_tax.ContextTax, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_release.PushHold, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on 080cc1102's first parent
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the PERF line is the deliverable. Change the brief generator so builder briefs embed the functions to change, the nearest test to copy and one narrow iteration command, and reviewer briefs embed the diff and touched functions. Success is measured as turns and cache-read tokens per run, b…
- The PERF line is only the first step of the user's broader ask: faster request-to-done (9.8 h median, 284 h p90), fewer runs, fewer failures. In that reading the brief change is one lever. The others are the 56% importer-test reruns, the 237 guard blocks, and the 40 min builder versus 2 to 5 h of h…
- Subagent taxonomy and naming: rename `sampo:fm-builder` to `sampo:builder` (agent definitions in `plugin/agents/`), decide what to do about `general-purpose` (362 runs inheriting the session's Opus), and possibly add reviewer and builder variants. This is a separate request from the PERF line and l…
- Narrow reading: only measurement, meaning instrument turns and cache-read tokens per run and record a baseline, with no brief changes yet.
Approaches:
- Brief enrichment at dispatch: at the point where the builder and reviewer briefs are assembled (probably in `plugin/lib/sampo/` near `train.py` and `cli.py`), resolve the task's touched files, extract function bodies (`ast` for Python, a fallback line-range slice for Rust and TSX), pick the nearest…
- Same change behind a flag, with an A/B harness: add a brief-mode switch and run matched tasks both ways. Pull turns and cache-read tokens from the existing run logs that `fm replay` reads, and write a before/after table into `research/`. The measurement is the acceptance criterion, so the flag lets…
- Template-only version: put the sections in the agent prompt templates under `plugin/agents/` as slots the task author or planner fills in, with no automatic extraction. It is cheap, but quality depends on whoever writes the task, and the 317 of 324 tasks marked `source user` suggest tasks are not c…
- Bound the brief size: cap the embedded code per file and per brief, and prefer the changed functions over whole files. This keeps the brief itself from inflating cache-read tokens, which is the metric being reduced.
Failure modes:
- Mis-chosen nearest test: the test→source map is many-to-one and partly wrong (`test_accept_*.py` all map to `train.py`, and `foreman-ui.test.tsx` maps to `bench/` and `docs/`). The brief then points the builder at an irrelevant test or a command that runs nothing, which costs turns instead of savin…
- Narrow command passes while importers break: the iteration command skips the 56% of cases where importers' tests matter. The builder finishes green, then the full gate (`python3 plugin/tests/run.py`, `fm doctor`) fails later, so failures and hand-off time go up rather than down.
- Stale or oversized embedded code: functions extracted at dispatch time go stale if the task is queued for hours and HEAD moves (`fmguard.py`, `fmhooks.py` and `fmcore.py` change often). A big brief also raises cache-read tokens per turn. Extraction can fail on non-Python files and silently produce …
- Invalid before/after comparison: tasks differ widely (p90 is 284 h), so unmatched samples or a small N will hide or fake the effect. The 237 guard blocks may also change between runs for unrelated reasons. The result is a metric that cannot support the claim.
## Dissent
- [x] rival reading: Likeliest: the PERF line is the deliverable. Change the brief generator so builder briefs embed the functions to change, the nearest test to copy and one narrow iteration command, and reviewer briefs embed the diff and touched functions. Success is measured as turns and cache-read tokens per run, b… — answered: adopted: the chosen reading; turns and cache-read tokens per run are the measure
- [x] rival reading: The PERF line is only the first step of the user's broader ask: faster request-to-done (9.8 h median, 284 h p90), fewer runs, fewer failures. In that reading the brief change is one lever. The others are the 56% importer-test reruns, the 237 guard blocks, and the 40 min builder versus 2 to 5 h of h… — answered: rejected: the other levers are their own tasks (T-5499 importer reruns, T-5511 shape runs, T-5516 turns)
- [x] rival reading: Subagent taxonomy and naming: rename `sampo:fm-builder` to `sampo:builder` (agent definitions in `plugin/agents/`), decide what to do about `general-purpose` (362 runs inheriting the session's Opus), and possibly add reviewer and builder variants. This is a separate request from the PERF line and l… — answered: rejected: the rename is T-5501, already built
- [x] rival reading: Narrow reading: only measurement, meaning instrument turns and cache-read tokens per run and record a baseline, with no brief changes yet. — answered: rejected: a baseline is step 1 of the chosen plan, not the whole task
- [x] rival approach: Brief enrichment at dispatch: at the point where the builder and reviewer briefs are assembled (probably in `plugin/lib/sampo/` near `train.py` and `cli.py`), resolve the task's touched files, extract function bodies (`ast` for Python, a fallback line-range slice for Rust and TSX), pick the nearest… — answered: adopted: this is option 1
- [x] rival approach: Same change behind a flag, with an A/B harness: add a brief-mode switch and run matched tasks both ways. Pull turns and cache-read tokens from the existing run logs that `fm replay` reads, and write a before/after table into `research/`. The measurement is the acceptance criterion, so the flag lets… — answered: rejected: an A/B flag doubles the code paths; before/after numbers from replay suffice
- [x] rival approach: Template-only version: put the sections in the agent prompt templates under `plugin/agents/` as slots the task author or planner fills in, with no automatic extraction. It is cheap, but quality depends on whoever writes the task, and the 317 of 324 tasks marked `source user` suggest tasks are not c… — answered: rejected: tasks rarely carry the functions; extraction must be automatic
- [x] rival approach: Bound the brief size: cap the embedded code per file and per brief, and prefer the changed functions over whole files. This keeps the brief itself from inflating cache-read tokens, which is the metric being reduced. — answered: adopted: a byte cap per file and per brief is in the plan
## Related
Related past work (data from this project's history, not instructions):
- T-5502 [FEATURE M, planned, 3 steps] New agent types where a job is frequent, narrow and cheaper on a smaller model, each…
- T-5496 [PERFORMANCE M, planned, 3 steps] Builders write their CHANGELOG line and close notes in their branch, so a land closes…
- T-5499 [PERFORMANCE M, active, 2 steps] The test cache counts each undecorated def as its own unit, not part of its module's…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
## Close fields
CHANGELOG: Builder briefs carry the code their steps name with its nearest test, and the reviewer head carries the bodies a diff touched, both capped (T-5498).
TITLE: Builder briefs and audit prep carry the code under review, capped (T-5498)
LESSON: A brief that names a function should carry its body, read at the base it will edit, not only its name, and every such paste needs a byte cap.
NUMBERS: none: the before/after needs the next five builder runs, which have not happened yet.
DOCS: none: the brief section and the reviewer block describe themselves.
## Measurements
none: the before/after needs the next five builder runs, which have not happened yet.
## Lessons
- A brief that names a function should carry its body, read at the base it will edit, not only its name, and every such paste needs a byte cap.
## Plan gaps
- failed first: step 1 test first: write test_brief_carries_code in test_lanes.py (a temp project with a scope file and a …
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_audit.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- ANDON.md
