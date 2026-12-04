---
id: T-3612
type: CLEAN
tier: S
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/cli.py, plugin/tests/test_gate_friction.py]
depends_on: []
source: self
created: 2026-11-07T04:30:02Z
updated: 2026-11-07T13:54:58Z
base: 05789586736ae7ea22d1724ba53efdec61331fd1
base_tree: 4f6024cba7f44e6cdc88d6f237ac67a5620df3e9
predict_minutes: 1
predict_attempts: 1
plan0_at: 2026-11-07T04:34:05Z
plan0_scope: []
lane_stop: merged 2026-11-07T11:11:21Z
verified: strong
---
# Guessed sampo verbs with no hint cost retries: events.jsonl unknown_word counts 21x…
## Raw request
> CLEAN: guessed sampo verbs with no hint cost retries: events.jsonl unknown_word counts 21x version/--version, 18x models, 11x task scope, 5x where, plus lane awaiting and affected; add a hint for each in the TOMBSTONES/ALIASES tables (cli.py ~6513, ~8958): task scope -> sampo task set ID --scope, --version prints the plugin version, models -> the verb that lists local models (self-improvement pass)
## Interpretation
Agents guess sampo verbs that don't exist (state/events.jsonl unknown_word: --version/version 21, models 18, task scope 11, where 6, task approve 7, lane awaiting 3, affected 1) and each costs a retry with only an edit-distance guess. Each top guess should either run what it meant or name the real verb in one line.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo --version and sampo version print the plugin version; models, where, task scope, scope, lane awaiting, affected and task approve each name the real verb — verify with `nice -n 10 python3 plugin/tests/run.py test_gate_friction`
## Non-goals
## Approach (options → choice → why)
Options: (1) aliases for every guess; (2) a new GUESSES hint table; (3) reuse what exists: a real root --version (reads plugin.json via doctor._version only when asked), version as an ALIASES entry to it, and FOLDED's did-you-mean hint for the rest (models -> code models, where -> wiring, scope -> task set ID scope+=a,b, awaiting -> next, affected -> check --affected, approve -> task set ID approved=true). Choice: 3. Why: aliases would be wrong for models (code models list would run a Sampo Code request) and task scope (task set takes scope+=, not --add); FOLDED already prints the hint on the parser's error path; no new verb does new work.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests: --version/version print plugin.json's version; each guess names its real verb
2. [x] Root --version, version alias, FOLDED hints for the guesses
3. [x] Run test_gate_friction, test_tombstones and the CLI speed/help tests
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_gate_friction.Typos.test_version_prints_the_plugin_version test_gate_friction.Typos.test_guessed_verbs_name_the_real_one_and_run_nothing` → ✗ exit 1 · Ran 2 tests in 370.3s (1 jobs, 16 at a time; slowest: Typos 1s) / FAILED (1 classes: test_gate_friction.Typos) [ran] [tree b66ca9eabd4e] [world 2f1906870a] (2026-11-07T04:40:27Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_gate_friction` → exit 0 · Ran 14 tests in 20.4s (2 jobs, 16 at a time; slowest: Typos 5s, Flakes 2s) / OK [ran] [tree 23500b4ca1a3] [world 2f1906870a] (2026-11-07T04:41:13Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py test_tombstones test_help test_cli_speed test_gate_friction` → exit 0 · Ran 33 tests in 105.1s (10 jobs, 16 at a time; slowest: ForkServer 10s, Typos 4s, Flakes 3s) / OK [ran] [tree 23500b4ca1a3] [world 2f1906870a] (2026-11-07T04:42:49Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree f8e136774b60] (2026-11-07T13:54:31Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_gate_friction` → exit 0 · Ran 14 tests in 1.6s (2 jobs, 16 at a time; slowest: Typos 1s, Flakes 0s) / OK [ran] [tree f8e136774b60] [world 2f1906870a] (2026-11-07T13:54:37Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_gate_friction.Typos.test_version_prints_the_plugin_version test_gate_friction.Typos.test_guessed_verbs_name_the_real_one_and_run_nothing` → exit 0 · Ran 2 tests in 0.8s (1 jobs, 16 at a time; slowest: Typos 0s) / OK [ran] [tree f8e136774b60] [world 2f1906870a] (2026-11-07T13:54:37Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree f8e136774b60] (2026-11-07T13:54:37Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree f8e136774b60] (2026-11-07T13:54:37Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree f8e136774b60] (2026-11-07T13:54:37Z)
- (audit self) `lane review before merge, review findings fixed in a further round; self audit after the merge` → no findings [tree f8e136774b60] (2026-11-07T13:54:37Z)
## Log
- 2026-11-07T04:30:02Z created
- 2026-11-07T04:33:55Z set tier=S
- 2026-11-07T04:33:56Z planned: it has criteria and steps
- 2026-11-07T04:34:01Z lane: ~/.claude/foreman.lanes/T-3612 on foreman/T-3612
- 2026-11-07T04:34:05Z focused
- 2026-11-07T04:34:05Z predicted from its closes: 1 min, 1 attempt(s)
- 2026-11-07T11:11:21Z merged foreman/T-3612 in merge train
- 2026-11-07T13:54:30Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_gate_friction.py']
- 2026-11-07T13:54:30Z scope: widened at merge to the reviewed lane's own diff (aa9dccfda), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T13:54:54Z done
- 2026-11-07T13:54:57Z committed 52aa736f1 (1 file)
- 2026-11-07T13:54:58Z lane removed: ~/.claude/foreman.lanes/T-3612; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3555 [FEATURE S, active, 2 steps] Cli: unknown verbs 'lane awaiting', 'where', 'task scope' got no suggestion…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state
- decision 2026-11-04: [costly] [confidence: 85%] Sampo's trained models learn only from outcomes, user-written text and labels, and local-model traces graded by tests, ne…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Behaviour lock
none: a builder lane; its own suites ran green in the lane before and after its edits, and the full gates run at this close
## Lessons
- Make a guessed verb an alias only when every argument it might take means the same thing under the real verb; otherwise give a hint, because an alias that matches only the first word can run a different command.
## Plan gaps
- failed first: step 1 Failing tests: --version/version print plugin.json's version; each guess names its real verb
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/tests/test_gate_friction.py
