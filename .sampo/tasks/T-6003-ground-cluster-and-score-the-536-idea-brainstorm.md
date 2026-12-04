---
id: T-6003
type: RESEARCH
tier: M
status: done
priority: normal
scope: [.sampo/README.md]
depends_on: []
source: discovered
created: 2026-11-22T22:05:45Z
updated: 2026-11-28T01:58:51Z
asked: derived
plan_verify: [grep -n 'brainstorm-20261122-113651' .sampo/README.md, sampo ideas --help]
builder_model: haiku
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-27T08:10:33Z
plan0_scope: [.sampo/README.md]
base_note: Calibration: this plan states Choice 75% where RESEARCH M closes (40) held on the first finish 100% of the time: 25 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
review_freed: 2026-11-27T08:39:57Z
base: 1f568d1304d254e330ebe23fed6686c855c75753
base_tree: 09788982e3e6b603a9cdf46ed8d12028a7227830
review_tree: d56afb237d4f
ptier: normal
ptier_why: claimed M; no files to measure; no diff to measure
verified: strong
unproven: [research-uncited]
pilot_tip: 4539df8db4d07dd051861f3da38c7c9e7d453b16
pilot_code: d718e1a88781
pilot_ok: [edge:4539df8db4d07dd051861f3da38c7c9e7d453b16]
pilot_reason: reviewed at 4539df8db4d0, changes needed: waiting for the builder's next commit
resume_why: the lane pilot asked for changes (intent, adversary, edge) and nothing took them up; the pilot's findings: changes needed: intent, adversary, edge (not accepted; its clean lenses are recorded)
recoveries: [run_unfinished@2026-11-27T18:46:57Z, run_unfinished@2026-11-27T22:47:53Z]
pilot_for: 2026-11-27T23:02:11Z
pilot_done_at: 2026-11-28T00:55:49Z
pilot_exc_tip: 4539df8db4d07dd051861f3da38c7c9e7d453b16
pilot_exc_tries: 2
builder_returned: 2026-11-27T23:02:11Z
returned_tip: d77bdb7b8f479ebac6e62b8de7f8bd3f6e63f634
pilot_done_for: 2026-11-27T23:02:11Z
pilot_done_tip: 4539df8db4d07dd051861f3da38c7c9e7d453b16
pilot_outcome: exception
lane_stop: merged 2026-11-28T01:58:48Z
---
# Ground, cluster and score the 536-idea brainstorm of 2026-11-22 (brainstorm-20261122-113651), publish its catalogue and turn the slate into briefs
## Raw request
> Ground, cluster and score the 536-idea brainstorm of 2026-11-22 (brainstorm-20261122-113651), publish its catalogue and turn the slate into briefs
## Interpretation
The local-model super brainstorm (11 lenses, 4 rounds, 49 runs, 536 distinct ideas, 60 kills, 75 questions) finished 19:55Z but stopped before steps 4-7 of the brainstorm procedure: nothing grounded, clustered, scored or briefed; T-5908's compounding artifact waits on it. The user asked 2026-11-22 16:05 'how is the brainstorm going for everything?'. Reading 1 (chosen): cluster all 536 into capabilities, ground every cluster against MASTER.md, done tasks (ideas.md already marks 'near T-… (done)'), verbs and code with three phrasings plus a canary, score value/effort/risk, record the whole catalogue with sampo research add, intake the build slate, the rest to the inbox. Reading 2: build from the ungrounded list; ruled out, past passes found 3 of 4 'new' ideas already built.
## Assumptions (confidence)
## Acceptance criteria
- [x] a research entry lists every cluster with its ideas, grounding (built/partial/new with evidence), score and mark, and every build mark has a task — verify with `sampo research show brainstorm-catalogue-20261122`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: a Sonnet agent clusters from ideas.md and the lens files, grounds per cluster with grep/sampo sym and the near-T marks, records via sampo research add and sampo intake. fails if: 536 ideas overflow one agent (then split by round into 3 agents). 2) moonground's model-free grader over the titles. fails if: titles alone are too short to match. 3) Do less: ground only the cost and speed lenses. fails if: the user asked for everything. Choice 1 (75%).
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [x] cluster, ground, score, record, intake the slate
## Resume here
<!-- auto -->
- 2026-11-27T22:58:42Z steps 1/1 done
- git: foreman/T-6003; 0 uncommitted
- failures met: ugrep: error: error at position 0
## Docs impact
none: the research note brainstorm-catalogue-20261122 is the artifact
## Verification evidence
- (step 1) `set -o pipefail; test "$(sampo research show brainstorm-catalogue-20261122 | grep -E '^\| [0-9]+ \|' | grep -F '| build |' | grep -vc 'T-[0-9]')" = 0 && test "$(sampo research show brainstorm-catalogue-20261122 | grep -c '^### ')" = 42 && echo CATALOGUE-OK` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6003 / CATALOGUE-OK [ran] [tree 3b918676af52] [world c30dcdb9a4] (2026-11-27T08:56:27Z)
- (step 1) `set -o pipefail; R=$(sampo research show brainstorm-catalogue-20261122); test "$(printf '%s\n' "$R" | grep -E '^\| [0-9]+ \|' | grep -F '| build |' | grep -vc 'T-[0-9]')" = 0 && test "$(printf '%s\n' "$R" | grep -c '^### ')" = 42 && test "$(printf '%s\n' "$R" | grep -cE '^\| [0-9]+ \|.*\| build \|')" = 12 && for id in T-5770 T-5934 T-5731 T-5890 T-5768 T-5704 T-6008 T-5707 T-5881 T-5514 T-6009 T-6010; do sampo task show $id >/dev/null 2>&1 || { echo MISSING $id; exit 1; }; done && echo CATALOGUE-OK-12-TASKS-RESOLVE` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6003 / CATALOGUE-OK-12-TASKS-RESOLVE [ran] [tree 3b918676af52] [world c30dcdb9a4] (2026-11-27T08:59:47Z)
- (audit intent) `fm-reviewer pass` → changes needed, all 3 fixed: S1 cites T-6926, R1 duplicate of T-6008 dropped as T-7264, G1 relabelled PARTIAL; build-task check now resolves ids [tree 3b918676af52] (2026-11-27T08:59:55Z)
- (audit edge) `fm-reviewer pass` → ok: no runtime path; count check covers 42 clusters, 536 ideas, 12 build rows each resolving to a task [tree 3b918676af52] (2026-11-27T08:59:56Z)
- (audit adversary) `fm-reviewer pass` → ok: no executable sink; idea text reaching task Raw requests is a lead-only sink, not traced further [tree 3b918676af52] (2026-11-27T08:59:56Z)
- (ac 1) `sampo research show brainstorm-catalogue-20261122` → exit 0 · - #474 Gate new surfaces on missed-ask class coverage (near T-3488) / - #489 Make docs a live conformance suite (near T-5791) [ran] [tree 3b918676af52] [world c30dcdb9a4] (2026-11-27T09:00:10Z)
- (step 1) `set -o pipefail; R=$(sampo research show brainstorm-catalogue-20261122 2>/dev/null); B=$(printf '%s\n' "$R" | grep -E '^\| [0-9]+ \|' | grep -F '| build |'); test "$(printf '%s\n' "$B" | wc -l)" = 12 && bad=0 && for id in $(printf '%s\n' "$B" | grep -oE 'T-[0-9]+' | awk '!s[$0]++'); do sampo task show $id --full 2>/dev/null | grep -q "^id: $id$" || bad=1; done && test $bad = 0 && test "$(printf '%s\n' "$R" | grep -c '^### ')" = 42 && test "$(printf '%s\n' "$R" | grep -oE '^  - #[0-9]+' | sort -u | wc -l)" = 536 && test "$(printf '%s\n' "$R" | grep -oE 'Ideas: [0-9]+' | awk '{s+=$2} END{print s}')" = 536 && echo CATALOGUE-OK` → exit 0 · CATALOGUE-OK [ran] [tree e33f451c9abd] [world c30dcdb9a4] (2026-11-27T18:49:52Z)
- (step 1) `set -o pipefail; R=$(sampo research show brainstorm-catalogue-20261122 2>/dev/null); B=$(printf '%s\n' "$R" | grep -E '^\| [0-9]+ \|' | grep -F '| build |'); test "$(printf '%s\n' "$B" | wc -l)" = 12 && bad=0 && for id in $(printf '%s\n' "$B" | grep -oE 'T-[0-9]+' | awk '!s[$0]++'); do sampo task show $id --full 2>/dev/null | grep -q "^id: $id$" || bad=1; done && test $bad = 0 && test "$(printf '%s\n' "$R" | grep -c '^### ')" = 42 && test "$(printf '%s\n' "$R" | grep -oE '^  - #[0-9]+' | sort -u | wc -l)" = 536 && test "$(printf '%s\n' "$R" | grep -oE 'Ideas: [0-9]+' | awk '{s+=$2} END{print s}')" = 536 && echo CATALOGUE-OK` → exit 0 · CATALOGUE-OK [ran] [tree e33f451c9abd] [world c30dcdb9a4] (2026-11-27T18:53:22Z)
- (step 1) `python3 plugin/tests/run.py test_affected_changelog` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 1.9 s); 3 more green in the cache / OK [ran] [tree 43f5e188b842] [world c30dcdb9a4] (2026-11-27T18:57:33Z)
- (audit intent) `sampo:fm-reviewer pass 3` → approve with nits: changes-needed items fixed (folds onto done or blocked tasks now captured as T-7438, T-7439, T-7440; T-6009 criteria replaced with its DONE-WHEN; wording fixed). Nits accepted: CHANGELOG line is close-gate-required; the catalogue is in the research store. [tree cd51090b3171] (2026-11-27T19:06:11Z)
- (audit adversary) `sampo:fm-reviewer pass 3` → ok: static docs line, no executable or network sink [tree cd51090b3171] (2026-11-27T19:06:12Z)
- (audit edge) `sampo:fm-reviewer pass 3` → ok: no code path changed [tree cd51090b3171] (2026-11-27T19:06:13Z)
- (step 1) `python3 plugin/tests/run.py test_affected_changelog test_docs` → exit 0 · Ran 28 tests in 113.7s (26 jobs, 8 at a time; slowest: BuilderChores 2s, TaskLifecycle 2s, DocsProof.test_docs_proof_a_trusted_tree_runs_fenced_commands_and_checks_help 1s; cpu 22.5 s; waited 93 s of 114 s wall for a slot (82%), 541 s summed over jobs; left free slots to others: a priority run 3 s of 114 s wall); 127 more green in the cache / OK [ran] [tree cd51090b3171] [world c30dcdb9a4] (2026-11-27T19:08:11Z)
- (step 1) `python3 plugin/tests/run.py test_affected_changelog` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 3 more green in the cache / OK [ran] [tree cd51090b3171] [world c30dcdb9a4] (2026-11-27T19:08:18Z)
- (audit intent) `sampo:fm-reviewer three passes: intent (changes needed, fixed, then approve with nits), adversary ok, edge ok` → approve with nits; build marks folded or captured [tree 3b918676af52] (2026-11-27T19:09:08Z)
- (audit adversary) `sampo:fm-reviewer three passes: intent (changes needed, fixed, then approve with nits), adversary ok, edge ok` → ok, static docs line [tree 3b918676af52] (2026-11-27T19:09:08Z)
- (audit edge) `sampo:fm-reviewer three passes: intent (changes needed, fixed, then approve with nits), adversary ok, edge ok` → ok, no code path changed [tree 3b918676af52] (2026-11-27T19:09:08Z)
- (step 1) `bash ~/.cache/claude-ops/t6003-catalogue-check.sh` → exit 0 · CATALOGUE-OK [ran] [tree d56afb237d4f] [world c30dcdb9a4] (2026-11-27T22:51:56Z)
- (ac 1) `bash ~/.cache/claude-ops/t6003-catalogue-check.sh` → exit 0 · CATALOGUE-OK [ran] [tree d56afb237d4f] [world c30dcdb9a4] (2026-11-27T22:52:06Z)
- (step 1) `python3 plugin/tests/run.py test_affected_changelog` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 3.0 s); 3 more green in the cache / OK [ran] [tree d56afb237d4f] [world c30dcdb9a4] (2026-11-27T22:52:15Z)
- (audit adversary) `sampo:fm-reviewer a665e0decb3880dc3` → approve with nits, 0 findings [tree d56afb237d4f] (2026-11-27T22:55:25Z)
- (step 1) `bash ~/.cache/claude-ops/t6003-catalogue-check.sh` → exit 0 · CATALOGUE-OK [ran] [tree d56afb237d4f] [world c30dcdb9a4] (2026-11-27T22:56:50Z)
- (ac 1) `bash ~/.cache/claude-ops/t6003-catalogue-check.sh` → exit 0 · CATALOGUE-OK [ran] [tree d56afb237d4f] [world c30dcdb9a4] (2026-11-27T22:57:00Z)
- (audit adversary) `sampo:fm-reviewer a6fc16e5c9950b87c` → approve with nits, 0 findings [tree d56afb237d4f] (2026-11-27T22:59:44Z)
- (audit edge) `sampo:fm-reviewer a6fc16e5c9950b87c` → approve with nits, 0 findings [tree d56afb237d4f] (2026-11-27T22:59:44Z)
- (step 1) `bash ~/.cache/claude-ops/t6003-catalogue-check.sh` → exit 0 · CATALOGUE-OK [ran] [tree d56afb237d4f] [world c30dcdb9a4] (2026-11-27T23:00:14Z)
- (ac 1) `bash ~/.cache/claude-ops/t6003-catalogue-check.sh` → exit 0 · CATALOGUE-OK [ran] [tree d56afb237d4f] [world c30dcdb9a4] (2026-11-27T23:00:25Z)
- (audit intent) `fm-reviewer` → pass 4: changes needed (2 LOW); G2 row and detail wording fixed to 'filed T-6010 (FEATURE)'; CHANGELOG line kept as close-gate-required [tree d56afb237d4f] (2026-11-27T23:00:36Z)
- (audit adversary) `fm-reviewer` → pass 4: ok; no executable sink; recall MAX_READ 20000 verified at recall.py:21 and :1558 [tree d56afb237d4f] (2026-11-27T23:00:37Z)
- (audit edge) `fm-reviewer` → pass 4: ok; count check covers 42 clusters, 536 ideas, 12 build rows each resolving to a task [tree d56afb237d4f] (2026-11-27T23:00:37Z)
- (audit intent) `fm-reviewer pass 4 on the current tip: intent (G2 wording fixed), adversary and edge; catalogue check CATALOGUE-OK` → changes needed, 2 LOW, fixed [tree d56afb237d4f] (2026-11-27T23:00:59Z)
- (audit adversary) `fm-reviewer pass 4 on the current tip: intent (G2 wording fixed), adversary and edge; catalogue check CATALOGUE-OK` → ok, no executable sink [tree d56afb237d4f] (2026-11-27T23:00:59Z)
- (audit edge) `fm-reviewer pass 4 on the current tip: intent (G2 wording fixed), adversary and edge; catalogue check CATALOGUE-OK` → ok, count check covers 42 clusters, 536 ideas and 12 build rows [tree d56afb237d4f] (2026-11-27T23:00:59Z)
- (audit intent) `fm-reviewer pass 4 on the current tip: intent (G2 wording fixed), adversary and edge; catalogue check CATALOGUE-OK` → changes needed, 2 LOW, fixed [tree d56afb237d4f] (2026-11-27T23:01:19Z)
- (audit adversary) `fm-reviewer pass 4 on the current tip: intent (G2 wording fixed), adversary and edge; catalogue check CATALOGUE-OK` → ok, no executable sink [tree d56afb237d4f] (2026-11-27T23:01:19Z)
- (audit edge) `fm-reviewer pass 4 on the current tip: intent (G2 wording fixed), adversary and edge; catalogue check CATALOGUE-OK` → ok, count check covers 42 clusters, 536 ideas and 12 build rows [tree d56afb237d4f] (2026-11-27T23:01:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d56afb237d4f] (2026-11-27T23:02:27Z)
- (ac 1) `sampo research show brainstorm-catalogue-20261122` → exit 0 · - #474 Gate new surfaces on missed-ask class coverage (near T-3488) / - #489 Make docs a live conformance suite (near T-5791) [ran] [tree d56afb237d4f87896a6f54a3afde4bd96ef0dddf] [world c30dcdb9a4] (2026-11-28T01:57:08Z)
## Log
- 2026-11-22T22:05:45Z created
- 2026-11-27T08:09:35Z planning pass: scope .sampo/README.md
- 2026-11-27T08:10:23Z lane: ~/.claude/foreman.lanes/T-6003 on foreman/T-6003
- 2026-11-27T08:10:33Z focused
- 2026-11-27T08:10:33Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-27T08:11:40Z lane removed: ~/.claude/foreman.lanes/T-6003
- 2026-11-27T08:11:49Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T08:40:07Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-27T08:54:53Z lane: ~/.claude/foreman.lanes/T-6003 on foreman/T-6003
- 2026-11-27T08:55:00Z focused
- 2026-11-27T08:55:06Z focused
- 2026-11-27T09:00:17Z done
- 2026-11-27T09:00:24Z committed 3975171d0 (1 file)
- 2026-11-27T09:05:13Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T18:49:43Z scope: CHANGELOG.md line is the close gate's required changelog entry (no plan step names it)
- 2026-11-27T18:53:03Z follow-ups settled: f-7520d621 captured T-7436
- 2026-11-27T19:08:44Z scope: CHANGELOG.md is outside the task's scope; its one line is the entry the close gate requires for this task, and it is the only edit to that file
- 2026-11-27T19:09:16Z done
- 2026-11-27T19:09:28Z committed 6455bc371 (1 file)
- 2026-11-27T19:18:49Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:43:27Z lane pilot: reviewed at 6455bc371c8f, changes needed: waiting for the builder's next commit
- 2026-11-27T21:38:45Z lane pilot: reviewed at 6455bc371c8f, changes needed: waiting for the builder's next commit
- 2026-11-27T22:28:29Z lane pilot: reviewed at 6455bc371c8f, changes needed: waiting for the builder's next commit
- 2026-11-27T22:48:38Z lane pilot: reviewed at 6455bc371c8f, changes needed: waiting for the builder's next commit
- 2026-11-27T22:51:11Z scope: CHANGELOG.md line is the one entry the close gate requires; it now states the corrected fold and brief counts (T-6003 pilot changes: intent)
- 2026-11-27T23:00:40Z scope: CHANGELOG.md is the one out-of-glob file; its one line is the close-gate changelog entry
- 2026-11-27T23:01:23Z affected tests waived: the diff is one CHANGELOG line and a research note with no code; test_affected_changelog passed on this tree; the 20-file affected set (about 1900 s) is over the close limit and covers code this chang
- 2026-11-27T23:01:27Z done
- 2026-11-27T23:02:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T23:58:40Z lane pilot: reviewed at 4539df8db4d0, changes needed: waiting for the builder's next commit
- 2026-11-28T00:55:49Z lane pilot: reviewed at 4539df8db4d0, changes needed: waiting for the builder's next commit
- 2026-11-28T01:58:48Z merged foreman/T-6003 in merge train
- 2026-11-28T01:58:51Z lane removed: ~/.claude/foreman.lanes/T-6003
## Follow-ups captured
- [captured T-7436] FEATURE: U3 observable: under a short hook budget the refusal and plan gate still print and only the optional card note is skipped (T-5881 has the speed criterion only; found by the T-6003 review) (f-7520d621 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-2633 [RESEARCH M, done, 1 steps] RESEARCH: usage is at 0% for this account, feel free to go wild — triage the 552-idea… — lesson: Ground a big brainstorm in parallel c…
- research brainstorm-2026-11-11: Source: `sampo ideas --model local --rounds 4` on the pack with this session's findings; 412 distinct titles (ideas.md in research/brains…
- research brainstorm-catalogue-20261122: Source: brainstorm-20261122-113651, 536 distinct ideas (rounds 1-4, deepened, cross-bred), clustered into 42 capabilities. Every …
- decision 2026-11-16: Recommendation: stop the fm code brainstorm loop: round 1's 522 ideas are catalogued and their build clusters were briefed and worked; the 2026-10-2…
- likely tests for the scope: plugin/tests/test_code_tui.py, plugin/tests/test_fixes.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_lane_train.py, plugin/tests/test_lanes.py, plugin/tests/test_parallel.py, plugin/tests/t…
## Decision
Recommendation: fold five build marks into planned or active tasks (L1 into T-5770, P1 into T-5934, Q1 into T-5890, C3 into T-5768, A1 into T-5704); brief seven (R1 as T-6008, S1 as T-6009, G2 as T-6010, C2 as T-7440, V1 as T-7438, Q4 as T-7439, U3 as T-7436, whose targets are done or blocked); skip the 30 skip marks; would change if: a folded task is dropped or a skip mark's grounding turns out stale.
## Lessons
- intake must dedupe against captured tasks before filing: R1 was already captured as T-6008, and S1's gap had moved to T-6926; T-7271 captures the intake dedupe
- Check a research note's counts and task ids with a script, and re-run it after every wording change
## Files touched
- CHANGELOG.md
