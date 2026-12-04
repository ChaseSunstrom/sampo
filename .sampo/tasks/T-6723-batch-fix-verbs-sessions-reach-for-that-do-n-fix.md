---
id: T-6723
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_needs.py, plugin/tests/test_verbs_nopipe.py, plugin/tests/test_gate_friction.py]
depends_on: []
source: self
created: 2026-11-26T01:50:44Z
updated: 2026-11-30T03:32:38Z
asked: derived
batch: [T-4199, T-4402]
plan_verify: [python3 -m pytest plugin/tests/test_reach_needs.py -q, python3 -m pytest plugin/tests/test_verbs_nopipe.py -q, python3 -m pytest plugin/tests/test_cli.py -q]
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-29T23:53:22Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_needs.py, plugin/tests/test_verbs_nopipe.py]
builder_model: haiku
review_tree: 5acae8d3f604
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning]
pilot_for: tip:fd441f48ce64e85e00afdc85346a4d065f8c1a6f
reviewed_tip: fd441f48ce64e85e00afdc85346a4d065f8c1a6f
accepted_tip: fd441f48ce64e85e00afdc85346a4d065f8c1a6f
accepted_at: 1795998104.7
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:fd441f48ce64e85e00afdc85346a4d065f8c1a6f
pilot_done_tip: fd441f48ce64e85e00afdc85346a4d065f8c1a6f
pilot_done_at: 2026-11-30T00:21:55Z
builder_returned: 2026-11-30T00:30:14Z
returned_tip: fd441f48ce64e85e00afdc85346a4d065f8c1a6f
lane_stop: merged 2026-11-30T03:29:43Z
---
# Batch: FIX: verbs sessions reach for that do n…; FIX: the unknown-word recorder (cli.py,…
## Raw request
> T-4199: FIX: verbs sessions reach for that do not exist (friction digest 2026-11-11): sampo lane status (2 sessions), sampo lease status / lease ls, sampo step, sampo search, task new --priority. Answer each with the existing verb (lane list, lease list, task step, find) as an alias or a did-you-mean that names it
> T-4402: FIX: the unknown-word recorder (cli.py, the friction digest's missing verbs and flags) counts an option's free-text value as a flag: 'task ac --against RUN compares…' is prose. Take unknown flags from argparse's own leftover list, not from the raw argv; test: sampo task step 1 '--x is a word' writes no unknown_word event. Real misses it did find: 'lane status' has no pointer to 'lane list', 'task new --priority' none to 'capture --urgent'
## Interpretation
Reading 1: do T-4199, T-4402 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6723. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4199: FIX: verbs sessions reach for that do not exist (friction digest 2026-11-11): sampo lane… works
- [x] T-4402: FIX: the unknown-word recorder (cli.py, the friction digest's missing verbs and flags)… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-4199: FIX: verbs sessions reach for that do not exist (friction digest 2026-11-11): sampo lane…
2. [x] T-4402: FIX: the unknown-word recorder (cli.py, the friction digest's missing verbs and flags)…
## Resume here
<!-- auto -->
- 2026-11-30T00:10:46Z steps 2/2 done
- git: foreman/T-6723; 2 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_gate_friction.py
- touched since last checkpoint: plugin/tests/test_zz_probe_t6723.py, plugin/tests/test_gate_friction.py, plugin/lib/sampo/cli.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py -k test_a_verb_sessions_reach_for_names test_gate_friction` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Typos 1s; cpu 1.6 s) / OK [ran] [tree e964c671d717] [world c30dcdb9a4] (2026-11-30T00:00:59Z)
- (step 2) `python3 plugin/tests/run.py -k test_an_unknown_word_is_a_flag test_gate_friction` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Typos 0s; cpu 1.4 s) / OK [ran] [tree e964c671d717] [world c30dcdb9a4] (2026-11-30T00:01:08Z)
- `python3 plugin/tests/run.py -k test_a_verb_sessions_reach_for_names test_gate_friction` → ✗ exit 1 · Ran 1 tests in 7.1s (1 jobs, 16 at a time; slowest: Typos 0s; cpu 6.4 s) / FAILED (1 classes: test_gate_friction.Typos) (start tree + this task's tests) [ran] [tree e964c671d717] [world c30dcdb9a4] (2026-11-30T00:01:29Z)
- `python3 plugin/tests/run.py -k test_a_verb_sessions_reach_for_names test_gate_friction` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Typos 1s; cpu 1.6 s) / OK [ran] [tree e964c671d717] [world c30dcdb9a4] (2026-11-30T00:01:29Z)
- `python3 plugin/tests/run.py -k test_an_unknown_word_is_a_flag test_gate_friction` → ✗ exit 1 · Ran 1 tests in 7.9s (1 jobs, 16 at a time; slowest: Typos 0s; cpu 6.8 s) / FAILED (1 classes: test_gate_friction.Typos) (start tree + this task's tests) [ran] [tree e964c671d717] [world c30dcdb9a4] (2026-11-30T00:01:43Z)
- `python3 plugin/tests/run.py -k test_an_unknown_word_is_a_flag test_gate_friction` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Typos 0s; cpu 1.4 s) / OK [ran] [tree e964c671d717] [world c30dcdb9a4] (2026-11-30T00:01:43Z)
- (audit self) `reviewed the cli.py and test diff line by line` → no findings: _LEFTOVER reset per parse, raw-argv fallback only when argparse left none, hint keys from the typed words, prose with a space never recorded [tree f427482cf42b] (2026-11-30T00:11:57Z)
- (ac 1) `python3 plugin/tests/run.py -k Typos test_gate_friction` → exit 0 · Ran 12 tests in 4.3s (1 jobs, 6 at a time; slowest: Typos 3s; cpu 2.7 s) / OK [ran] [tree f427482cf42b] [world c30dcdb9a4] (2026-11-30T00:12:10Z)
- (ac 2) `python3 plugin/tests/run.py -k Typos test_gate_friction` → exit 0 · Ran 12 tests in 4.3s (1 jobs, 6 at a time; slowest: Typos 3s; cpu 2.7 s) / OK [ran] [tree f427482cf42b] [world c30dcdb9a4] (2026-11-30T00:12:10Z)
- (audit self) `self: parser error path reviewed line by line (see diff)` → no findings [tree f427482cf42b] (2026-11-30T00:12:10Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5acae8d3f604] (2026-11-30T00:21:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5acae8d3f604] (2026-11-30T00:21:09Z)
## Log
- 2026-11-26T01:50:44Z created
- 2026-11-27T12:29:01Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_needs.py, plugin/tests/test_verbs_nopipe.py
- 2026-11-29T23:53:18Z lane: ~/.claude/foreman.lanes/T-6723 on foreman/T-6723
- 2026-11-29T23:53:22Z focused
- 2026-11-29T23:53:22Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-29T23:53:34Z focused
- 2026-11-29T23:55:33Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/reach.py', 'plugin/tests/test_reach_needs.py', 'plugin/tests/test_verbs_nopipe.py', 'plugin/tests/test_gate_friction.py']
- 2026-11-29T23:55:34Z scope widened: plugin/tests/test_gate_friction.py holds the Typos tests for these unknown-word cases (T-4199/T-4402 tests go beside the existing ones)
- 2026-11-30T00:11:57Z scope: plugin/tests/test_zz_probe_t6723.py was a temporary probe test, created and deleted during this task; it is not in the tree (git status shows no such file). No scope widening is needed.
- 2026-11-30T00:12:33Z done
- 2026-11-30T00:12:46Z committed fd441f48ce (3 files)
- 2026-11-30T00:30:14Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:29:43Z merged foreman/T-6723 in merge train
- 2026-11-30T03:32:38Z lane removed: ~/.claude/foreman.lanes/T-6723
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- T-6670 [SECURITY L, done, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: A w…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_zz_probe_t6723.py
- plugin/tests/test_gate_friction.py
- plugin/lib/sampo/cli.py
