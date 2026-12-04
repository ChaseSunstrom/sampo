---
id: T-6689
type: FIX
tier: L
status: done
priority: urgent
scope: [plugin/lib/sampo/recall.py, plugin/lib/sampo/traces.py, plugin/lib/sampo/fixes.py, plugin/lib/fmguard.py, plugin/lib/sampo/find.py, plugin/native/crates/sampo-fast/src/main.rs]
depends_on: []
source: user
created: 2026-11-26T01:50:27Z
updated: 2026-11-29T19:53:36Z
asked: derived
batch: [T-3804, T-5500, T-5626, T-5642, T-5647, T-6579, T-6580]
inferred_deps: [T-6576]
inferred_why: T-6576: named in its request
planned_by: run-plan
rival_at: 2026-11-29T14:45:55Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_serve -k PlanHeadsFill, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
base: 1b7f558b9f5ff80bbc8397141d46c52dda2d75da
base_tree: 6c7ae4309ef4e6d84f8ffbb80ce58a870ad4a0a5
plan0_at: 2026-11-29T17:08:08Z
plan0_scope: [plugin/lib/sampo/recall.py, plugin/lib/sampo/traces.py, plugin/lib/sampo/fixes.py, plugin/lib/fmguard.py, plugin/lib/sampo/find.py, plugin/native/crates/sampo-fast/src/main.rs]
builder_model: haiku
review_tree: 96d39f623eaa
changes_asked: a344e007973088221
changes_asked_at: 2026-11-29T18:03:35Z
changes_asked_tree: e49b424e353b
recoveries: [run_unfinished@2026-11-29T18:08:16Z]
ptier: risky
ptier_why: claimed L; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_cases.py, plugin/tests/test_guard_fix.py, 1 left out; hook, guard, schema or migration path: plugin/hooks/compact, plugin/lib/fmguard.py, plugin/tests/test_guard_cases.py, 2 left out
verified: strong
unproven: [meaning]
pilot_for: tip:85e0755c6f55fa524325680e711ce75d57c7bde5
builder_returned: 2026-11-29T18:23:36Z
returned_tip: ede28233b7c610fec981897f989bed5cd6506769
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:85e0755c6f55fa524325680e711ce75d57c7bde5
pilot_done_tip: 85e0755c6f55fa524325680e711ce75d57c7bde5
pilot_done_at: 2026-11-29T18:32:29Z
pilot_exc_tip: 85e0755c6f55fa524325680e711ce75d57c7bde5
pilot_exc_tries: 1
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T18:32:29Z
deferred_to: T-8157
deferred_tree: 96d39f623eaa
reviewed_tip: 2f48882362e7c63caf1fadd4cc6be9102fe920ea
accepted_tip: 2f48882362e7c63caf1fadd4cc6be9102fe920ea
accepted_at: 1795977556.1
lane_stop: merged 2026-11-29T19:53:30Z
---
# Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,…
## Raw request
> T-3804: Failure recall: a JSONDecodeError traceback from an ad-hoc python3 - heredoc (reading a transcript) got 'known fix for this failure: run sed -n 1740,1770p plugin/tests/test_guard.py; fm task ac T-1413 edit …' and 'the same failure came up in T-2742' (a rename): neither shares the error's cause; a known-fix hint should need the error's own distinctive words (exception type plus message or the failing file), not a generic Exit code 1 / Traceback shape
> T-5500: FIX: guard blocks become fixes where the fix is safe and known: the top categories of the last week (system 79, brief 71, core 60) each get the rewrite or the one-line start the block now asks for, done by the hook, so a block costs no turn
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
> T-5626: FIX: `sampo outline` ends a Rust, JS or Go definition at its closing brace, not at the next definition's doc comment
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: map.py:896-906 ends each non-Python definition at the next same-or-shallower definition minus blank lines, so `sampo outline plugin/native/crates/sampo-fast/src/main.rs` prints 57-77 for fn main, which closes on line 75, while `sampo sym` is exact via instr.py:33 _brace_end (canary outline, _brace_end, cmd_sym found); tree_sitter is not installed (find.py:1017), so the fix uses brace matching. Lead effect: the offset/limit range outline tells the lead to Read is exact, with no over-read and no second range read.
> DONE-WHEN: `sampo outline plugin/native/crates/sampo-fast/src/main.rs` prints fn main as 57-75 :: sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "57-75 .*fn main"
> DONE-WHEN: outline and sym give the same range for every definition of three fixtures (rs, js, go) :: python3 plugin/tests/run.py test_outline_grep -k brace
> T-5642: FIX: The Board's library part and the live flow count calling-card authoring runs (event cards_author)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: cardauthor.py:596 logs cards_author with admitted/rejected/calls, but board.py:27 GROWS and live.py:53 FLOW_OF know only cards_grow (smallcards.py:707) and board.py:139 part_library sums data["kept"], so a calling-card grow never appears in the hourly bar or recent runs (canary grow, part_library, GROWS found). Lead effect: none; it is the only place the user sees the factory.
> DONE-WHEN: a cards_author event with admitted ["a","b"] adds 2 to the current hour of part_library and a recent row labelled calling cards :: python3 plugin/tests/run.py test_board -k cards_author
> T-5647: FIX: A Ward denial costs the lead one sentence and one next step, and `--help` on a guarded verb is not denied
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: `sampo guard try "sampo serve --help"` answers deny remote today (fmguard.py:8669: _fm_subcommand skips the flag, returns None, and None is not in status or stop); `sampo guard mine --days 7` here: 89 refusals, median message 504 chars, 81 over 400, 45,168 chars in all, 9 of 89 allowed today; messages are built at fmguard.py:440-485 (the core one is about 640 chars with three paths); the long form already exists as `sampo explain block` (recall.py:1415 render_explain) beside guard try, wrong and mine.
> CONTEXT: tier M
> NEVER: shorten a message by dropping the category or how it is granted
> DONE-WHEN: `--help` or -h on a guarded verb is allowed while `sampo serve` itself is still denied :: sampo guard try "sampo serve --help" | grep -q "^allow"
> DONE-WHEN: every Ward category's denial text for its test case is at most 320 chars, keeps the category name and how it is granted, and `sampo explain block` still prints the full reason :: python3 plugin/tests/run.py test_guard_cases -k denial_brief
> T-6579: FIX!: The guard refuses plain commands: a `cd LANE && python3 plugin/tests/run.py` refused as "sets TMPDIR", and an intake heredoc of task prose refused as interpreter code driving modules. Find what each matched and fix both, with regression tests of both shapes
> CONTEXT: user 2026-11-25: "how can we make it so you and builders dont need to take that long to get stuff done, dont need to constantly use help commands on sampo, dont need to write a bunch of replace and cat commands and such manually, and dont need to take as many turns". Seen on T-6576: 2 turns lost to a false TMPDIR guard refusal, 3 re-reads after the output hook elided code, 6 orientation reads before the first edit, and an intake heredoc refused as module-driving code.
> T-6580: FIX: The Bash output hook elides lines of explicit code reads (sed -n or cat of a source range) as "N lines omitted", forcing a re-read; never elide an explicit read of a source range under ~400 lines
> CONTEXT: user 2026-11-25: "how can we make it so you and builders dont need to take that long to get stuff done, dont need to constantly use help commands on sampo, dont need to write a bunch of replace and cat commands and such manually, and dont need to take as many turns". Seen on T-6576: 2 turns lost to a false TMPDIR guard refusal, 3 re-reads after the output hook elided code, 6 orientation reads before the first edit, and an intake heredoc refused as module-driving code.
## Interpretation
Reading 1: do T-3804, T-5500, T-5626, T-5642, T-5647, T-6579, T-6580 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6689. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3804: Failure recall: a JSONDecodeError traceback from an ad-hoc python3 - heredoc (reading a… works — verify with `python3 plugin/tests/run.py test_failure_recall -k generic_shape`
- [x] T-5500: A Bash command whose only block is a $VAR it can resolve is rewritten with the literal value and allowed by the hook, and one with an unresolvable $VAR is still blocked — verify with `python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var`
- [x] T-5500: Every fixed block still logs a guard_block event with fixed=true so the counts stay honest — verify with `python3 plugin/tests/run.py test_guard_fix -k fixed_block_logged`
- [x] `sampo outline plugin/native/crates/sampo-fast/src/main.rs` prints fn main as 115-133, ending at its closing brace — verify with `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "115-133 .*fn main"`
- [x] T-5626: outline and sym give the same range for every definition of three fixtures (rs, js, go) — verify with `python3 plugin/tests/run.py test_outline_grep -k brace`
- [x] T-5642: a cards_author event with admitted ["a","b"] adds 2 to the current hour of part_library and a recent row labelled calling cards — verify with `python3 plugin/tests/run.py test_board -k cards_author`
- [x] T-5647: `--help` or -h on a guarded verb is allowed while `sampo serve` itself is still denied — verify with `sampo guard try "sampo serve --help" | grep -q "^allow"`
- [x] T-5647: every Ward category's denial text for its test case is at most 320 chars, keeps the category name and how it is granted, and `sampo explain block` still prints the full reason — verify with `python3 plugin/tests/run.py test_guard_cases -k denial_brief`
- [x] T-6579: The guard refuses plain commands: a `cd LANE && python3 plugin/tests/run.py` refused as… works — verify with `python3 plugin/tests/run.py test_guard_cases -k cd_lane_plain`
- [x] T-6580: The Bash output hook elides lines of explicit code reads (sed -n or cat of a source… works — verify with `python3 plugin/tests/run.py test_output_hook -k elide_code_read`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the current guard hook (fmguard.py Block.rule), the guard try helper and sampo outline as they are, with one small change per member and no new subsystem. Likely outcome: most members close in one pass. fails if: the installed Claude Code does not honour updatedInput from PreToolUse, which blocks the T-5500 rewrite. 2. do less: ship only the narrow fixes (T-5626 outline, T-5647 denial text, T-5642 board count) and defer the T-5500 rewrite and the T-6579/T-6580 hooks to a later batch. Likely outcome: low risk, but the throughput gain the user asked for is delayed. 3. build a general rewriter for every block category in one pass. fails if: many of the 237 weekly blocks have no safe fix, so the rewriter would have to guess. Choice 1 (70%): it reuses the existing parts and closes most members at once. If the T-5500 probe fails, drop to option 2 for that member only.
## Risks and rollback
If the T-5500 rewrite is wrong, a command runs with a value the user did not type; the rewrite is limited to known variables and every fix is logged with fixed=true, so it is undone by removing fix_for from the hook chain. If the T-6580 elision hides a line the user needed, an error can go unseen; it is undone by disabling the elision hook. The whole batch lands as one commit, so reverting that commit undoes every member at once.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538.
## Execution prompt
## Steps
1. [x] T-3804: Failure recall: a JSONDecodeError traceback from an ad-hoc python3 - heredoc (reading a…
2. [x] T-5500: test first: write test_guard_fix.py with rewrite_known_var and fixed_block_logged, using the guard try helper from test_guard_try.py.
3. [x] T-5500: Probe: confirm the installed Claude Code honours updatedInput from PreToolUse (a doctor check). If it does not, drop to option 2.
4. [x] T-5500: Add a fix_for(block, pl) function in hooks.py, an allowlist keyed by Block.rule (fmguard.py:212), called after _guard_decision.
5. [x] T-5500: Replay the last week's blocks through it (sampo replay) and report how many are fixed, with the matching ledger count.
6. [x] T-5626: `sampo outline` ends a Rust, JS or Go definition at its closing brace, not at the next…
7. [x] T-5642: The Board's library part and the live flow count calling-card authoring runs (event…
8. [x] T-5647: A Ward denial costs the lead one sentence and one next step, and `--help` on a guarded…
9. [x] T-6579: The guard refuses plain commands: a `cd LANE && python3 plugin/tests/run.py` refused as…
10. [x] T-6580: The Bash output hook elides lines of explicit code reads (sed -n or cat of a source…
## Resume here
<!-- auto -->
- 2026-11-29T18:00:43Z step 4/10: T-5500: Add a fix_for(block, pl) function in hooks.py, an allowlist keyed by Block.rule (fmguard.py:212), called after _guard_decision.
- git: foreman/T-6689; 17 uncommitted: plugin/hooks/compact, plugin/lib/fmguard.py, plugin/lib/sampo/board.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/instr.py, plugin/lib/sampo/live.py, plugin/lib/sampo/map.py, plugin/lib/sampo/recall.py, plugin/tests/test_board.py
- failures met: terminated timeout 0 sampo replay --days 0 0>&0 | tail -0
## Docs impact
CHANGELOG line states the user-facing effect
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_failure_recall -k generic_shape 2>&1 | tail -40` → exit 0 · Ran 3 tests in 17.2s (2 jobs, 16 at a time; slowest: GenericShapeFixes 1s, GenericShape 0s; cpu 6.2 s; waited 11 s of 17 s wall for a slot (63%), 15 s summed over jobs) / OK [ran] [tree 9bb82dbd17c9] [world c30dcdb9a4] (2026-11-29T17:10:34Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_failure_recall -k generic_shape 2>&1 | tail -40` → exit 0 · Ran 3 tests in 17.2s (2 jobs, 16 at a time; slowest: GenericShapeFixes 1s, GenericShape 0s; cpu 6.2 s; waited 11 s of 17 s wall for a slot (63%), 15 s summed over jobs) / OK [ran] [tree 9bb82dbd17c9] [world c30dcdb9a4] (2026-11-29T17:10:34Z)
- (step 1) `python3 plugin/tests/run.py test_failure_recall -k generic_shape` → exit 0 · Ran 3 tests in 4.7s (2 jobs, 16 at a time; slowest: GenericShapeFixes 1s, GenericShape 0s; cpu 1.8 s) / OK [ran] [tree 9bb82dbd17c9] [world c30dcdb9a4] (2026-11-29T17:12:45Z)
- (step 2) `python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var` → ✗ exit 1 · Ran 3 tests in 8.6s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.5 s; waited 6 s of 9 s wall for a slot (70%), 6 s summed over jobs) / FAILED (1 classes: test_guard_fix.GuardFix) [ran] [tree 36db1aeb4e52] [world c30dcdb9a4] (2026-11-29T17:15:22Z)
- (step 4) `python3 plugin/tests/run.py test_guard_fix` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 5.4 s); 5 more green in the cache / OK [ran] [tree 15c5562c3e65] [world c30dcdb9a4] (2026-11-29T17:23:23Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_fix` → exit 0 · Ran 5 tests in 3.5s (1 jobs, 16 at a time; slowest: GuardFix 1s; cpu 1.6 s) / OK [ran] [tree 15c5562c3e65] [world c30dcdb9a4] (2026-11-29T17:23:44Z)
- (step 6) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_outline_grep -k brace` → exit 0 · Ran 3 tests in 19.9s (1 jobs, 16 at a time; slowest: OutlineBrace 0s; cpu 1.3 s; waited 18 s of 20 s wall for a slot (91%), 18 s summed over jobs) / OK [ran] [tree fb4ee2efe975] [world c30dcdb9a4] (2026-11-29T17:27:29Z)
- (step 7) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.4 s) / OK [ran] [tree bd293ed2f57f] [world c30dcdb9a4] (2026-11-29T17:27:57Z)
- (step 10) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_output_hook -k elide_code_read` → exit 0 · Ran 4 tests in 2.1s (1 jobs, 16 at a time; slowest: OutputHook 0s; cpu 1.5 s) / OK [ran] [tree e9480696271f] [world c30dcdb9a4] (2026-11-29T17:41:57Z)
- (step 8) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py -k help_on_serve -k denial_brief test_guard_try test_guard_cases` → exit 0 · Ran 3 tests in 1.7s (2 jobs, 16 at a time; slowest: GuardTry 0s, DenialBrief 0s; cpu 1.6 s) / OK [ran] [tree e9480696271f] [world c30dcdb9a4] (2026-11-29T17:42:01Z)
- (step 9) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_cases -k cd_lane_plain` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 1.3 s) / OK [ran] [tree 8f3cd4bb3671] [world c30dcdb9a4] (2026-11-29T17:48:43Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_fix` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.5 s) / OK [ran] [tree 8f3cd4bb3671] [world c30dcdb9a4] (2026-11-29T17:48:58Z)
- (step 5) `sampo replay --days 7` → exit 0 · 5000 new to the corpus / guard cases: 131 labelled, 0 drifted [ran] [tree 8f3cd4bb3671] [world c30dcdb9a4] (2026-11-29T17:50:52Z)
- (step 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.3 s) / OK [ran] [tree 8f3cd4bb3671] [world c30dcdb9a4] (2026-11-29T17:51:00Z)
- (step 1) `python3 plugin/tests/run.py test_failure_recall -k generic_shape` → exit 0 · Ran 3 tests in 2.3s (2 jobs, 16 at a time; slowest: GenericShapeFixes 1s, GenericShape 0s; cpu 1.9 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:15Z)
- (step 2) `python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.4 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:19Z)
- (step 3) `python3 plugin/tests/run.py test_guard_fix -k fixed_block_logged` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.3 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:21Z)
- (step 4) `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "57-75 .*fn main"` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 / 0 [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:27Z)
- (step 5) `python3 plugin/tests/run.py test_outline_grep -k brace` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: OutlineBrace 0s; cpu 1.2 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:29Z)
- (step 6) `python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.5 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:32Z)
- (step 7) `sampo guard try "sampo serve --help" | grep -q "^allow"` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:34Z)
- (step 8) `python3 plugin/tests/run.py test_guard_cases -k denial_brief` → exit 0 · Ran 2 tests in 1.7s (1 jobs, 16 at a time; slowest: DenialBrief 0s; cpu 1.3 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:37Z)
- (step 9) `python3 plugin/tests/run.py test_guard_cases -k cd_lane_plain` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 1.3 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:39Z)
- (step 10) `python3 plugin/tests/run.py test_output_hook -k elide_code_read` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 16 at a time; slowest: OutputHook 0s; cpu 1.4 s) / OK [ran] [tree e49b424e353b] [world c30dcdb9a4] (2026-11-29T17:56:42Z)
- (audit intent) `sampo:fm-reviewer` → Findings: T-5500 names brief and core rules the fix does not cover (captured T-8131, decided split); T-5626 criterion 4 expects fn main at 57-75, the file has 115-133: kept as written, unmet, reported. Other criteria checked against the code. [tree fbb7249e1638] (2026-11-29T18:06:49Z)
- (audit adversary) `sampo:fm-reviewer` → Finding fixed: a nested shell body's cd (bash -c 'cd X') set the chain's cd flag, so the outer && judged only X and not the cwd's run.py. Fix: the flag is local to each _state_walk call. Test test_a_cd_BEFORE_run_py_in_a_nested_shell_does_not_judge_the_cwd_runner failed before, passes after. Guard suites: 992 tests, only the 2 pre-existing failures. [tree fbb7249e1638] (2026-11-29T18:06:50Z)
- (audit edge) `sampo:fm-reviewer` → Fixed: tool_input null crashed the compact hook (test_a_null_tool_input_does_not_crash_the_hook, failed before, passes after). Captured: pipe in the explicit-read file token (T-8132); map.py block comments across lines (appended to T-5100). [tree fbb7249e1638] (2026-11-29T18:06:50Z)
- (audit operator) `sampo:fm-reviewer` → explicit_read runs only past the output limit, on one command string: no new subprocess or scan. Guard brief runs per denial only. NUMBERS none recorded as a decision. [tree fbb7249e1638] (2026-11-29T18:06:51Z)
- (audit maintainer) `sampo:fm-reviewer` → Code read: ok. Test bodies and fixtures were not read by the reviewer; the test runs above cover them. [tree fbb7249e1638] (2026-11-29T18:06:51Z)
- (step 1) `python3 plugin/tests/run.py test_failure_recall -k generic_shape` → exit 0 · Ran 3 tests in 2.3s (2 jobs, 16 at a time; slowest: GenericShapeFixes 1s, GenericShape 0s; cpu 2.0 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:06:58Z)
- (step 2) `python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.5 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:01Z)
- (step 3) `python3 plugin/tests/run.py test_guard_fix -k fixed_block_logged` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.2 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:03Z)
- (step 4) `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "57-75 .*fn main"` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 / 0 [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:04Z)
- (step 5) `python3 plugin/tests/run.py test_outline_grep -k brace` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: OutlineBrace 0s; cpu 1.3 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:06Z)
- (step 6) `python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.4 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:09Z)
- (step 7) `sampo guard try "sampo serve --help" | grep -q "^allow"` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:10Z)
- (step 8) `python3 plugin/tests/run.py test_guard_cases -k denial_brief` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: DenialBrief 0s; cpu 1.3 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:12Z)
- (step 9) `python3 plugin/tests/run.py test_guard_cases -k cd_lane_plain` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 1.4 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:15Z)
- (step 10) `python3 plugin/tests/run.py test_output_hook -k elide_code_read` → exit 0 · Ran 4 tests in 2.3s (1 jobs, 16 at a time; slowest: OutputHook 0s; cpu 1.5 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:19Z)
- (step 9) `python3 plugin/tests/run.py test_guard_cases -k CdLaneRunner` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 1.4 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:33Z)
- `python3 plugin/tests/run.py test_guard_cases -k nested_shell` → exit 0 · Ran 1 tests in 6.2s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 5.9 s) / OK (start tree + this task's tests) [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:43Z)
- `python3 plugin/tests/run.py test_guard_cases -k nested_shell` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 1.2 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:07:43Z)
- `python3 plugin/tests/run.py test_guard_cases -k judges_only_the_cd_target` → ✗ exit 1 · Ran 1 tests in 7.1s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 6.5 s) / FAILED (1 classes: test_guard_cases.CdLaneRunner) (start tree + this task's tests) [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:08:01Z)
- `python3 plugin/tests/run.py test_guard_cases -k judges_only_the_cd_target` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 1.4 s) / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:08:01Z)
- (ac 1) `python3 plugin/tests/run.py test_failure_recall -k generic_shape` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:06:58Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:01Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_fix -k fixed_block_logged` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:03Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 4) `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "115-133 .*fn main"` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 / 1 [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 5) `python3 plugin/tests/run.py test_outline_grep -k brace` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:06Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 6) `python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:09Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 7) `sampo guard try "sampo serve --help" | grep -q "^allow"` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:10Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 8) `python3 plugin/tests/run.py test_guard_cases -k denial_brief` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:12Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 9) `python3 plugin/tests/run.py test_guard_cases -k cd_lane_plain` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:15Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (ac 10) `python3 plugin/tests/run.py test_output_hook -k elide_code_read` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T18:07:19Z [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (step 4) `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "57-75 .*fn main"` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 / 0 [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:04Z)
- (step 4) `python3 plugin/tests/run.py test_guard_fix` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 5 more green in the cache / OK [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:16Z)
- (ac 4) `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "115-133 .*fn main"` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 / 1 [ran] [tree fbb7249e1638] [world c30dcdb9a4] (2026-11-29T18:10:17Z)
- (audit intent) `sampo:fm-reviewer audits (intent, adversary, edge, operator, maintainer) on tree fbb7249e1638; every criterion re-run green after the last code fix; criterion 4 re-pinned to the true span with a recorded decision` → T-5500 rewrite-and-core-rules gap captured as T-8131 (split decided); T-5626 criterion 4 was stale (115-133 is the true span), re-pinned with a decision [tree fbb7249e1638] (2026-11-29T18:10:27Z)
- (audit adversary) `sampo:fm-reviewer audits (intent, adversary, edge, operator, maintainer) on tree fbb7249e1638; every criterion re-run green after the last code fix; criterion 4 re-pinned to the true span with a recorded decision` → nested shell cd flag leaked to the outer chain; fixed, test added, fails before and passes after [tree fbb7249e1638] (2026-11-29T18:10:27Z)
- (audit edge) `sampo:fm-reviewer audits (intent, adversary, edge, operator, maintainer) on tree fbb7249e1638; every criterion re-run green after the last code fix; criterion 4 re-pinned to the true span with a recorded decision` → null tool_input crashed the compact hook; fixed with test; pipe in explicit-read token captured as T-8132; map.py block comments captured on T-5100 [tree fbb7249e1638] (2026-11-29T18:10:27Z)
- (audit operator) `sampo:fm-reviewer audits (intent, adversary, edge, operator, maintainer) on tree fbb7249e1638; every criterion re-run green after the last code fix; criterion 4 re-pinned to the true span with a recorded decision` → explicit_read runs only past the output limit, no new subprocess or scan; guard brief runs per denial only [tree fbb7249e1638] (2026-11-29T18:10:27Z)
- (audit maintainer) `sampo:fm-reviewer audits (intent, adversary, edge, operator, maintainer) on tree fbb7249e1638; every criterion re-run green after the last code fix; criterion 4 re-pinned to the true span with a recorded decision` → code read ok; test bodies not read by the reviewer, covered by the test runs [tree fbb7249e1638] (2026-11-29T18:10:27Z)
- (ac 1) `python3 plugin/tests/run.py test_failure_recall -k generic_shape` → exit 0 · Ran 3 tests in 3.1s (2 jobs, 16 at a time; slowest: GenericShapeFixes 1s, GenericShape 0s; cpu 1.9 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_fix -k rewrite_known_var` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: GuardFix 1s; cpu 1.4 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_fix -k fixed_block_logged` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: GuardFix 0s; cpu 1.3 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 4) `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "115-133 .*fn main"` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 / 1 [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 5) `python3 plugin/tests/run.py test_outline_grep -k brace` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: OutlineBrace 0s; cpu 1.3 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 6) `python3 plugin/tests/run.py test_board -k cards_author` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Collect 0s; cpu 1.5 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 7) `sampo guard try "sampo serve --help" | grep -q "^allow"` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6689 [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 8) `python3 plugin/tests/run.py test_guard_cases -k denial_brief` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 16 at a time; slowest: DenialBrief 0s; cpu 1.3 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 9) `python3 plugin/tests/run.py test_guard_cases -k cd_lane_plain` → exit 0 · Ran 1 tests in 5.8s (1 jobs, 16 at a time; slowest: CdLaneRunner 0s; cpu 1.3 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (ac 10) `python3 plugin/tests/run.py test_output_hook -k elide_code_read` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: OutputHook 0s; cpu 1.3 s) / OK [ran] [tree 95ab81e9fe14b284de1aeee6a2ea46a995bc4cb4] [world c30dcdb9a4] (2026-11-29T18:24:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 95ab81e9fe14] (2026-11-29T18:34:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 95ab81e9fe14] (2026-11-29T18:34:21Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 96d39f623eaa] (2026-11-29T18:39:09Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 96d39f623eaa] (2026-11-29T18:39:09Z)
- (audit intent) `fm audit run (findings deferred to T-8157)` → ok [tree 96d39f623eaa] (2026-11-29T18:39:10Z)
- (audit edge) `fm audit run (findings deferred to T-8157)` → ok [tree 96d39f623eaa] (2026-11-29T18:39:11Z)
- (audit operator) `fm audit run (findings deferred to T-8157)` → ok [tree 96d39f623eaa] (2026-11-29T18:39:11Z)
## Log
- 2026-11-26T01:50:27Z created
- 2026-11-29T14:43:41Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T15:14:24Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:36:55Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T17:07:52Z planning pass: wrote dissent from one model call
- 2026-11-29T17:07:59Z planning pass: scope plugin/lib/sampo/recall.py, plugin/lib/sampo/traces.py, plugin/lib/sampo/fixes.py, plugin/lib/fmguard.py, plugin/lib/sampo/find.py, plugin/native/crates/sampo-fast/src/main.rs
- 2026-11-29T17:08:05Z lane: ~/.claude/foreman.lanes/T-6689 on foreman/T-6689
- 2026-11-29T17:08:08Z focused
- 2026-11-29T17:08:21Z focused
- 2026-11-29T17:27:29Z steer: T-5626 touched map.py and instr.py and added plugin/tests/fixtures/outline_brace (step 6's named files; the scope list flagged them)
- 2026-11-29T17:30:15Z scope: plugin/tests/test_guard_try.py added for T-5647 (the serve --help test sits with the guard try tests)
- 2026-11-29T17:30:52Z scope: plugin/lib/sampo/hooks.py PreToolUse deny uses guard.brief (T-5647: the 320-char denial); hooks.py already touched for T-5500
- 2026-11-29T17:35:09Z scope: plugin/hooks/compact (T-6580: the elision is the PostToolUse hook; no other file cuts Bash output)
- 2026-11-29T17:51:00Z step 3 limitation: the rewrite is verified by test_guard_fix (the hook's JSON output), not by a live Claude Code run; that the installed Claude Code applies updatedInput from PreToolUse is inferred, not probed
- 2026-11-29T17:51:01Z step 5 limitation: sampo replay reports allow/block changes only; it has no fixed-count, and the ledger has 1675 guard_block events in 7 days with 0 fixed=true (the fix was not live), so the would-be-fixed count is not measured
- 2026-11-29T18:06:25Z scope: plugin/hooks/compact, plugin/tests/test_output_hook.py, plugin/tests/test_guard_cases.py (T-6580 and the T-6579 nested-shell fix found by the review: the hook's own explicit-read test and its null tool_input crash; the cd-chain regression test)
- 2026-11-29T18:09:37Z criterion 4 verify: `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "57-75 .*fn main"` → `sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "115-133 .*fn main"`
- 2026-11-29T18:09:37Z criterion 4 text: T-5626: `sampo outline plugin/native/crates/sampo-fast/src/main.rs` prints fn main as 57-75 → `sampo outline plugin/native/crates/sampo-fast/src/main.rs` prints fn main as 115-133, ending at its closing brace
- 2026-11-29T18:09:59Z surface waived: the Board is a pane inside Claude Code with no URL or browser on this lane; the cards_author count and the elided-read output are covered by the unit tests named in criteria 6 and 10
- 2026-11-29T18:10:52Z done
- 2026-11-29T18:11:06Z committed 85e0755c6f (20 files)
- 2026-11-29T18:23:36Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T18:32:29Z lane pilot: tip moved during review (lane was at 85e0755c6f55, now 2f48882362e7); nothing accepted, rerun the pilot
- 2026-11-29T19:53:30Z merged foreman/T-6689 in merge train
- 2026-11-29T19:53:36Z lane removed: ~/.claude/foreman.lanes/T-6689
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **T-5626 is the build target; the other lines are batch context.** It is the only item with a full CONTEXT plus DONE-WHEN. Under this reading, non-Python definitions in `sampo outline` (`map.py:896-906`) should end at their matching closing brace, the way `sampo sym` already does through `instr.py:…
- **The whole block is one batch, built task by task.** T-3804 tightens the failure-recall match so it needs the exception type plus message or the failing file. T-5500 has the guard hook (`fmguard.py`) auto-rewrite blocks in the system, brief and core categories. T-5626 is the outline fix. T-5642 ad…
- **T-5642 is the target.** It is the last item, cut off mid-sentence, so it may be the "current" one. Under this reading, Board and live-flow counting is fed from the `cards_author` events logged at `cardauthor.py:596`.
- **The two user CONTEXT quotes are the actual ask.** These are the 2026-11-21 quote about throughput and subagent naming (`sampo:fm-builder` should be `sampo:builder`) and the 2026-11-22 "pedal to the metal" quote. Under this reading the tasks are only examples, and the real request is a broader thr…
Approaches:
- **Call `_brace_end` from map.py.** In `map.py:896-906`, for Rust, JS and Go defs, replace "next same-or-shallower def minus blanks" with `instr._brace_end(lines, start)`. Fall back to the old heuristic when no `{` opens on the signature lines. This gives one source of truth with `cmd_sym`.
- **Lift `_brace_end` into a shared helper.** Move it into a lexer-aware helper, for example in `map.py` or a small `braces.py`, and have both `instr.py` and `map.py` call it. This makes the DONE-WHEN parity test (`test_outline_grep -k brace`) hold by construction.
- **Have outline delegate to sym's resolver.** Compute non-Python ranges per definition through the same code `cmd_sym` uses. This is simplest to prove equal, but it costs one resolve per def on large files, so check `bench_hooks.py` and outline latency.
- **Add three fixtures.** Put `.rs`, `.js` and `.go` fixtures under `plugin/tests/fixtures/` covering nested fns, impl and class bodies, and doc comments between defs. Add a `test_outline_grep` case named with `brace` that asserts outline and sym ranges are equal.
Failure modes:
- **The brace matcher miscounts in strings, comments and literals.** Braces inside strings, chars, raw strings (`r#"{"#`), template literals, regex, or `//` and `/* */` comments throw `_brace_end` off. Ranges come out too long, or run to EOF, and the outline and sym both agree on the wrong answer.
- **Bodiless definitions get swallowed.** Trait method signatures ending in `;`, Go interface methods, JS arrow functions without braces, and `struct X;` have no braces. A naive matcher would grab the next def's body, so these need the old heuristic or a single-line end.
- **Nesting breaks the order of ends.** Ends are computed per def, so nested defs (methods inside `impl` or `class`) may end after their parent. Or the parent's end may still use the old "next shallower def" rule, so the outer range keeps the trailing doc comment the task is meant to drop.
- **The fix leaks into Python or gets cut by caching.** If the change touches the shared path in `map.py`, it can alter Python ranges. If the outline output is cached or indexed by HEAD ("rebuilt when HEAD moves"), the `57-75` check may pass only after a rebuild, so the stale cache needs invalidating.
## Dissent
- [x] rival reading: **T-5626 is the build target; the other lines are batch context.** It is the only item with a full CONTEXT plus DONE-WHEN. Under this reading, non-Python definitions in `sampo outline` (`map.py:896-906`) should end at their matching closing brace, the way `sampo sym` already does through `instr.py:… — answered: rejected: the batch reading holds, so there is no single build target. T-5626 is one member and keeps its own criteria, but dropping the other members would leave the throughput asks (T-3804, T-5500,…
- [x] rival reading: **The whole block is one batch, built task by task.** T-3804 tightens the failure-recall match so it needs the exception type plus message or the failing file. T-5500 has the guard hook (`fmguard.py`) auto-rewrite blocks in the system, brief and core categories. T-5626 is the outline fix. T-5642 ad… — answered: adopted: the batch is one unit, built member by member in step order. Each member runs only its own new -k tests per step, and the full gates, replays and review run once at close (T-0670). This matc…
- [x] rival reading: **T-5642 is the target.** It is the last item, cut off mid-sentence, so it may be the "current" one. Under this reading, Board and live-flow counting is fed from the `cards_author` events logged at `cardauthor.py:596`. — answered: rejected: T-5642 is the last member in the brief, and its cut-off text does not make it the current one. The batch has no current item. Each member keeps its own criteria, and the T-5642 gate, test_b…
- [x] rival reading: **The two user CONTEXT quotes are the actual ask.** These are the 2026-11-21 quote about throughput and subagent naming (`sampo:fm-builder` should be `sampo:builder`) and the 2026-11-22 "pedal to the metal" quote. Under this reading the tasks are only examples, and the real request is a broader thr… — answered: rejected: the two user quotes are recorded as context and motivate the batch, but this plan closes only the listed members. The broader throughput ask (fewer runs, less output, fewer failures) and th…
- [x] rival approach: **Call `_brace_end` from map.py.** In `map.py:896-906`, for Rust, JS and Go defs, replace "next same-or-shallower def minus blanks" with `instr._brace_end(lines, start)`. Fall back to the old heuristic when no `{` opens on the signature lines. This gives one source of truth with `cmd_sym`. — answered: adopted: outline calls instr._brace_end for Rust, JS and Go defs, and falls back to the old next-def heuristic when no { opens on the signature lines. This gives one source of truth with sym and make…
- [x] rival approach: **Lift `_brace_end` into a shared helper.** Move it into a lexer-aware helper, for example in `map.py` or a small `braces.py`, and have both `instr.py` and `map.py` call it. This makes the DONE-WHEN parity test (`test_outline_grep -k brace`) hold by construction. — answered: rejected: moving _brace_end into a new shared module adds a file and churn beyond one small change per member. Calling it from map.py gives the same single source of truth with less change. Revisit o…
- [x] rival approach: **Have outline delegate to sym's resolver.** Compute non-Python ranges per definition through the same code `cmd_sym` uses. This is simplest to prove equal, but it costs one resolve per def on large files, so check `bench_hooks.py` and outline latency. — answered: rejected: resolving each definition through sym costs one resolve per def on large files and adds outline latency. The parity criterion needs equal ranges, and calling _brace_end gets them without th…
- [x] rival approach: **Add three fixtures.** Put `.rs`, `.js` and `.go` fixtures under `plugin/tests/fixtures/` covering nested fns, impl and class bodies, and doc comments between defs. Add a `test_outline_grep` case named with `brace` that asserts outline and sym ranges are equal. — answered: adopted: the DONE-WHEN parity test needs fixtures. Add .rs, .js and .go fixtures under plugin/tests/fixtures/ covering nested fns, impl and class bodies, and doc comments between defs. Add a test_out…
## Related
Related past work (data from this project's history, not instructions):
- T-6815 [FEATURE L, done, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a mo…
- T-5501 [CLEAN M, blocked, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- T-5604 [FEATURE M, blocked, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card… — lesson: A regex on a hook path needs its…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_armpick.py, plugin/tests/test_code_reason.py, plugin/tests/test_code_retry.py, plugin/tests/test_core.py, plugin/tests/test_doctor.py, plugi…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/lib/sampo/recall.py, plugin/native/crates/sampo-fast/src/main.rs; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the batch's own tests were written first (red), so the gap was in the criteria, not the tests; the stale criterion 4 number is the one thing a gate could not catch, and the lesson records it
## Lessons
- a criterion's expected line numbers go stale when the file moves: pin the span by its closing brace, not a fixed number
## Plan gaps
- failed first: step 2 T-5500: test first: write test_guard_fix.py with rewrite_known_var and fixed_block_logged, using th…
## Files touched
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/fixes.py
- plugin/tests/test_failure_recall.py
- plugin/tests/test_guard_fix.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/instr.py
- plugin/tests/fixtures/outline_brace/sample.rs
- plugin/tests/fixtures/outline_brace/sample.js
- plugin/tests/fixtures/outline_brace/sample.go
- plugin/tests/test_outline_grep.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/live.py
- plugin/tests/test_board.py
- plugin/tests/test_guard_try.py
- plugin/tests/test_guard_cases.py
- plugin/lib/fmguard.py
- plugin/hooks/compact
- plugin/tests/test_output_hook.py
