---
id: T-8690
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/rules/sampo.md, plugin/lib/sampo/quality.py, plugin/tests/test_lanepilot_quality.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: user
created: 2026-11-30T06:55:06Z
updated: 2026-12-03T06:29:17Z
asked: derived
batch: [T-8683, T-8684, T-8685, T-8686, T-8687]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_mapmerge, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
inferred_deps: [T-6159, T-6814, T-8669, T-8670, T-8672]
inferred_why: T-6159: named in its request; T-6814: named in its request; T-8669: named in its request; T-8670: named in its request; T-8672: named in its request
lane_branch: foreman/T-8690
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T19:40:41Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T19:41:05Z
plan0_scope: [plugin/lib/sampo/claims.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/rules/sampo.md]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8690
paused_tree: 3fe922b3b850c58c9108bff237a78ebe51d1b51f
builder: 2026-12-03T06:29:17Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# one-shot quality round 2: cited claims, boundary rows, reuse inventory, range history, dead-end ledger
## Raw request
> T-8683: FIX: Every behavioural claim in a builder report cites the test that shows it, and an uncited claim is refused at return
>   740 round-2+ findings were untested claims; 913 of 941 fix rounds ran no test, and 723 of 955 were followed by another changes_asked.
>   Cause: the report is prose; nothing ties "handles the empty case" to a test node id, so the reviewer has to find the gap.
>   Fix: a builder or fixer report lists each claim as "claim -> test node id"; the pilot runs the named nodes on the lane tip at return and refuses a report whose claim names no node, or whose node is missing or red; the reviewer gets the claim table, not the prose.
>   Overlaps: T-8667 (edge and sibling lines, in T-8672), T-8641 (report from the tool log).
>   DONE-WHEN: a report claim with no test node, or with a node that does not exist, is refused at the builder's return :: python3 plugin/tests/run.py test_lanepilot
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8684: FEATURE: The brief lists boundary inputs for every signature the task touches, and the builder tests each one or names a waiver
>   Edge cases are the largest round-2+ class: 3,301 of 17,344 findings; about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case.
>   Cause: nothing names the edges before the builder starts, so each review round finds the next one.
>   Fix: the lane brief reads each touched function's parameters (Python ast; other languages through their adapters, by name pattern otherwise) and lists the boundary rows that apply: empty, None or missing, zero and negative, the largest size, unicode and spaces in paths, a repeated call; the report answers each row with a test node or "waived: why"; the pilot refuses a report that leaves a row unanswered.
>   Overlaps: T-8667 (in T-8672), T-6814.
>   DONE-WHEN: a brief for a diff touching def f(path: str, n: int) lists the empty, None, negative and unicode rows, and a report that skips one is refused :: python3 plugin/tests/run.py test_lanes test_lanepilot
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8685: FEATURE: The brief shows the helpers that already exist for what the task builds, and a new helper needs a reason
>   443 round-2+ findings were re-implemented helpers.
>   Cause: the builder sees the files it edits, not the repo's existing helpers, so it writes a second one.
>   Fix: the brief searches the symbol index for functions whose name or signature matches the task's verbs and nouns, and lists the top matches with path:line and first doc line; a builder diff that adds a def whose name or body closely matches an existing one must carry "new helper: why" in its report, else the pilot refuses it.
>   Overlaps: T-6159 (callers in the brief).
>   DONE-WHEN: a brief for a task about parsing durations lists the fixture's parse_duration, and a diff adding a near-copy without a reason is refused :: python3 plugin/tests/run.py test_lanes test_lanepilot
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8686: FEATURE: The brief carries the recent commit subjects of each range it touches
>   163 escapes were defects in code an earlier task had already changed; the brief's past part (cli.py:9758 BRIEF_SPILL) carries past review findings, not the history of the lines.
>   Cause: a builder never sees why a range looks the way it does, so it undoes an earlier fix.
>   Fix: for each touched function, the brief lists the last three commits that changed it (git log -L on the function's range, subjects and task ids only, one line each), spilled with the other parts when the brief is too long.
>   Overlaps: T-6159, T-5597.
>   DONE-WHEN: a fixture repo whose function changed three times shows those three subjects in the lane brief :: python3 plugin/tests/run.py test_lanes
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8687: FEATURE: Each lane keeps a dead-end ledger that its builder, fixer and reviewer rounds all read
>   1,868 refused commands in 323 sessions, 368 of them retried; each retry is a full turn.
>   Cause: a refusal or a failed approach in one round is not shown to the next round in the same lane.
>   Fix: the lane records each refused command and each abandoned approach (from the round's tool log and report) in one ledger under the lane; every later brief for that lane lists it as "already tried: what -> why it failed"; a command refused twice in one lane is not retried by the next round.
>   Overlaps: T-7797 (done), T-8662 (refusals name one next command, in T-8673).
>   DONE-WHEN: a command refused in a builder round appears in the fixer's brief for the same lane as a dead end :: python3 plugin/tests/run.py test_lanepilot
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
## Interpretation
Reading 1: do T-8683, T-8684, T-8685, T-8686, T-8687 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8690. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8683: a report claim with no test node, or with a node that does not exist, is refused at the builder's return — verify with `python3 plugin/tests/run.py test_lanepilot`
- [ ] T-8684: a brief for a diff touching def f(path: str, n: int) lists the empty, None, negative and unicode rows, and a report that skips one is refused — verify with `python3 plugin/tests/run.py test_lanes test_lanepilot`
- [ ] T-8685: a brief for a task about parsing durations lists the fixture's parse_duration, and a diff adding a near-copy without a reason is refused — verify with `python3 plugin/tests/run.py test_lanes test_lanepilot`
- [ ] T-8686: a fixture repo whose function changed three times shows those three subjects in the lane brief — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-8687: a command refused in a builder round appears in the fixer's brief for the same lane as a dead end — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: extend the existing lanepilot report and brief generators with a claim table, boundary rows, commit subjects from each touched range, and a dead-end ledger read by each round. Likely outcome: the one-shot rate rises without new machinery; fails if: the claim-to-node mapping cannot parse prose reports from older lanes, so those reports are refused on re-review. 2. Do less: enforce only the claim-to-node refusal (T-8683) and skip the rest. Likely outcome: unsupported claims stop, but edge cases, the largest round-2 class at 3,301 findings, stay uncovered. 3. Replace the builder return with a structured JSON schema for every field. Likely outcome: the reviewer loses the builder's reasoning prose and older lanes fail to parse. Choice 1 (60%): the report, brief and ledger seams already exist, and the legacy-report risk can be handled by accepting prose reports until a cutoff date.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_audit.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6698, T-6723, T-6768.
## Execution prompt
## Steps
1. [x] T-8683: Every behavioural claim in a builder report cites the test that shows it, and an uncited…
2. [x] T-8684: The brief lists boundary inputs for every signature the task touches, and the builder…
3. [x] T-8685: The brief shows the helpers that already exist for what the task builds, and a new…
4. [x] T-8686: The brief carries the recent commit subjects of each range it touches
5. [x] T-8687: Each lane keeps a dead-end ledger that its builder, fixer and reviewer rounds all read
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_quality` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 14 at a time; slowest: ; cpu 2.7 s); 16 more green in the cache / OK [ran] [tree e0986299d062] [world c30dcdb9a4] (2026-12-02T20:01:35Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_quality` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 14 at a time; slowest: ; cpu 2.7 s); 16 more green in the cache / OK [ran] [tree e0986299d062] [world c30dcdb9a4] (2026-12-02T20:11:24Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_quality` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 14 at a time; slowest: ; cpu 2.6 s); 16 more green in the cache / OK [ran] [tree e0986299d062] [world c30dcdb9a4] (2026-12-02T20:11:30Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot_quality` → exit 0 · Ran 0 tests in 4.7s (0 jobs, 14 at a time; slowest: ; cpu 2.6 s); 16 more green in the cache / OK [ran] [tree e0986299d062] [world c30dcdb9a4] (2026-12-02T20:11:36Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot_quality` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 14 at a time; slowest: ; cpu 2.6 s); 16 more green in the cache / OK [ran] [tree e0986299d062] [world c30dcdb9a4] (2026-12-02T20:11:43Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 0 tests in 29.1s (0 jobs, 14 at a time; slowest: ; cpu 14.6 s); 655 more green in the cache / OK [ran] [tree e0986299d062] [world c30dcdb9a4] (2026-12-02T20:19:43Z)
## Log
- 2026-11-30T06:55:06Z created
- 2026-11-30T08:52:30Z planning pass: wrote approach from one model call
- 2026-11-30T08:52:41Z planning pass: scope plugin/lib/sampo/claims.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/rules/sampo.md
- 2026-12-02T19:40:41Z lane: ~/.claude/foreman.lanes/T-8690 on foreman/T-8690
- 2026-12-02T19:41:05Z focused
- 2026-12-02T19:41:05Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T19:41:55Z focused
- 2026-12-02T19:47:07Z set scope=['plugin/lib/sampo/claims.py', 'plugin/lib/sampo/deadfeatures.py', 'plugin/lib/sampo/ledger.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/run.py', 'plugin/rules/sampo.md', 'plugin/lib/sampo/quality.py', 'plugin/tests/test_lanepilot_quality.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py']
- 2026-12-02T19:47:11Z scope widened: new pure module sampo/quality.py (claims, boundary rows, reuse inventory, range history, dead-end ledger), its tests in test_lanepilot_quality.py, wired into hooks._mark_builder (return check) and lanes (builder brief, fixes)
- 2026-12-02T20:57:47Z blocked: test_lanes MergeTrain.test_the_trains_lane_check_is_a_child_process fails (assert 'sampo.train' in the criterion check's parent args; parent is the train_trusting fixture). Full run: 1697 tests, 1 failure. Not confirmed on base: the base run was blocked by the guard. My diff does not touch train/fixtures.
- 2026-12-03T06:24:32Z lane removed: ~/.claude/foreman.lanes/T-8690 (branch foreman/T-8690 kept: not merged)
- 2026-12-03T06:25:46Z unblocked
- 2026-12-03T06:29:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8690.builder.md
- 2026-12-03T06:29:17Z builder brief past the 8000-char cap (12090 chars), briefed anyway: the kept branch carries most of the work; the builder finishes it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- T-8689 [FEATURE L, blocked, 4 steps] huge batch throughput: parallel member lanes, sweep manifests, per-site resume, intake auto-batch
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 7 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/claims.py, plugin/lib/sampo/cli.py, plugin/tests/run.py; re-ground the plan against them before editing
