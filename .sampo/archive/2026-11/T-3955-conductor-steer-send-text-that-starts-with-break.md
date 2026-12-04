---
id: T-3955
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus.py]
depends_on: []
source: discovered
created: 2026-11-08T17:17:20Z
updated: 2026-11-09T04:51:12Z
builder_model: sonnet
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T18:34:29Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus.py]
builder_returned: 2026-11-08T18:45:13Z
lane_stop_tip: c51890cf8f1a94251354f08f0b82decfaad924e8
recoveries: [merge_conflict@2026-11-09T03:03:36Z]
base: 980336296966bf312809873c05726cbf6c800dbe
base_tree: e133b6f89949ef844e47a8ef4d118929c846a57e
verified: strong
lane_stop: merged 2026-11-09T04:48:14Z
lane_verified: a6d556a1f3fd8703632e501b611890120d8c6b46
---
# Conductor steer and send: text starting with a dash reaches the remote bus after --
## Raw request
> conductor steer/send text that starts with '-' breaks the remote side's argparse (pass it after '--' on the remote command line) (found reviewing T-3932)
## Interpretation
S: cmd_conductor builds the remote command as 'bus send all QUOTED_TEXT [--type steer]'; a text beginning with a dash is read by the remote argparse as an option. Put the text after a literal -- so it is always a positional.
## Assumptions (confidence)
## Acceptance criteria
- [x] a send and a steer of text '-x fix it' build a remote command with the text after ' -- ' (options first) — verify with `python3 plugin/tests/run.py test_bus`
- [x] the remote send and steer commands both keep the text after ' -- ' and a plain text still arrives whole (updated old assertion) — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
Local (non-remote) conductor paths and the bus argparse itself stay as they are.
## Approach (options → choice → why)
1) do less: quote only. fails if: shlex.quote of a dash text is still read as an option. 2) use what exists: the same shlex.quote plus a literal -- before it; argparse treats everything after -- as positional. fails if: nargs words with -- keeps the -- token on this Python. Choice 2 (90%): smallest change, in the one place both commands are built.
## Risks and rollback
## Execution prompt
Files: plugin/lib/sampo/bus.py (cmd_conductor, send and steer branches), plugin/tests/test_bus.py. Write the red test first by copying test_send_to_one_remote_calls_only_that_remote_and_an_unknown_name_lists_the_known_ones: stub bus._ssh, call self.conductor('send','jarvis','-x fix it') and self.conductor('steer','-x fix it') and assert ' -- ' sits right before the quoted text, with --type steer ahead of it. Then change both f-strings. Check that the remote cmd_bus (nargs words) does not keep the '--' in the text; if it does, strip a leading '--' in cmd_bus.
## Steps
1. [x] Red first in plugin/tests/test_bus.py: copy test_send_to_one_remote_calls_only_that_remote_and_an_unknown_name_lists_the_known_ones (stub bus._ssh); send and steer the text '-x fix it' and assert the captured command has ' -- ' immediately before the quoted text and --type steer before the --
2. [x] plugin/lib/sampo/bus.py cmd_conductor: send branch (~line 782) builds 'bus send all -- QUOTED'; steer branch (~802) builds 'bus send all --type steer -- QUOTED'; update the old assertion in test_send_to_one_remote... to the new 'bus send all -- ' form; run test_bus
## Resume here
## Docs impact
none: internal command construction
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bus` → ✗ exit 1 · Ran 29 tests in 79.1s (6 jobs, 16 at a time; slowest: Watch 6s, Lease 4s, Approvals 4s; cpu 12.1 s); 2 more green in the cache / FAILED (1 classes: test_bus.Conductor) [ran] [tree 93712a4fc1c4] [world 3c28630d6b] (2026-11-08T18:38:21Z)
- (step 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 25 tests in 186.9s (11 jobs, 16 at a time; slowest: Lease 6s, Approvals 4s, Conductor 3s; cpu 12.4 s); 6 more green in the cache / OK [ran] [tree 51a76fe0f398] [world 3c28630d6b] (2026-11-08T18:43:35Z)
- (audit self) `read the two cmd_conductor lines in bus.py: remote 'bus send all -- <quoted text>' and 'bus send all --type steer -- <quoted text>' (the option moved before --); test_bus asserts '-x fix it' and plain text; argparse treats everything after -- as positional` → no issues [tree 51a76fe0f398] (2026-11-08T18:43:58Z)
- `python3 plugin/tests/run.py test_bus.Conductor` → ✗ exit 1 · Ran 7 tests in 3.9s (1 jobs, 16 at a time; slowest: Conductor 1s; cpu 3.6 s) / FAILED (1 classes: test_bus.Conductor) (start tree + this task's tests) [ran] [tree 4c1ce57a9adf] [world 3c28630d6b] (2026-11-09T04:06:17Z)
- `python3 plugin/tests/run.py test_bus.Conductor` → exit 0 · Ran 0 tests in 0.9s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 7 more green in the cache / OK [ran] [tree 4c1ce57a9adf] [world 3c28630d6b] (2026-11-09T04:06:17Z)
- (step 1) `python3 plugin/tests/run.py test_bus.Conductor` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.8 s); 7 more green in the cache / OK [ran] [tree 4c1ce57a9adf] [world 3c28630d6b] (2026-11-09T04:06:24Z)
- (step 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: Approvals 3s; cpu 1.3 s); 33 more green in the cache / OK [ran] [tree 4c1ce57a9adf] [world 3c28630d6b] (2026-11-09T04:06:28Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:06:28Z [ran] [tree 4c1ce57a9adf] [world 3c28630d6b] (2026-11-09T04:06:44Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T04:06:28Z [ran] [tree 4c1ce57a9adf] [world 3c28630d6b] (2026-11-09T04:06:44Z)
- (audit edge) `self: read the diff: both remote commands put options first, then --, then send all and the quoted text; the new test parses each built command back through the real parser and gets action send, words [all, text] and the type` → a text that is itself --type stop now stays text and the steer keeps its type; a plain text arrives whole; the remote's Python 3.11 argparse parses it the same (checked over ssh with a standalone parser) [tree 4c1ce57a9adf] (2026-11-09T04:06:44Z)
- (audit self) `self: read the diff: both remote commands put options first, then --, then send all and the quoted text; the new test parses each built command back through the real parser and gets action send, words [all, text] and the type` → no findings [tree 4c1ce57a9adf] (2026-11-09T04:06:44Z)
## Log
- 2026-11-08T17:17:20Z created
- 2026-11-08T18:25:23Z planned from capture
- 2026-11-08T18:25:37Z criterion 2 text: the existing remote send/steer assertions still pass (bus send all 'use the new parser' still appears) → the remote send and steer commands both keep the text after ' -- ' and a plain text still arrives whole (updated old assertion)
- 2026-11-08T18:25:37Z step 2 text: plugin/lib/sampo/bus.py cmd_conductor (send branch and steer branch, ~lines 782 and 802): command becomes bus send all [--type steer] -- QUOTED; then confirm cmd_bus's argparse (cli.py add bus, words nargs) accepts the -- form by running python3 plugin/tests/run.py test_bus and one local check: sampo bus send all -- '-x' --json is not needed, only if the test shows argparse eats the -- → plugin/lib/sampo/bus.py cmd_conductor: send branch (~line 782) builds 'bus send all -- QUOTED'; steer branch (~802) builds 'bus send all --type steer -- QUOTED'; update the old assertion in test_send_to_one_remote... to the new 'bus send all -- ' form; run test_bus
- 2026-11-08T18:34:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3955.builder.md
- 2026-11-08T18:34:29Z focused
- 2026-11-08T18:34:29Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T18:43:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T23:57:29Z land: parked: conflicts with foreman/build: plugin/tests/test_bus.py
- 2026-11-09T03:03:36Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-afb73497e94a99c23 removed, work kept on worktree-agent-afb73497e94a99c23 — recovery 1 of 2: merge conflict
- 2026-11-09T04:04:09Z lane: ~/.claude/foreman.lanes/T-3955 on foreman/T-3955
- 2026-11-09T04:04:13Z focused
- 2026-11-09T04:06:41Z steer: the -- goes before 'send all' (bus -- send all TEXT; bus --type steer -- send all TEXT): after 'send all' argparse had already given words its chunk and left the text unrecognized; a standalone parse checked it on Python 3.11 (the remote's), 3.12 and 3.14
- 2026-11-09T04:12:25Z done
- 2026-11-09T04:12:28Z committed 31cb558c6 (3 files)
- 2026-11-09T04:48:14Z merged foreman/T-3955 in merge train
- 2026-11-09T04:48:15Z lane removed: ~/.claude/foreman.lanes/T-3955
- 2026-11-09T04:51:12Z verified: the full suite is green on ce048ca6f, which contains a6d556a1f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- research orchestration-2026-11-08: Question: would it be good to have orchestrators managing orchestrators, agents messaging each other, small models and
- decision 2026-10-31: [costly] Tower filing waits for the user's call on the cold-read rule: Missions 5-8's files and the Mission 3-4 critiques stay unfiled after 4-12 pu…
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bus.py
## Close fields
CHANGELOG: Conductor send and steer put the remote text after --, so a message that starts with a dash is no longer read as an option by the remote bus (T-3955)
TITLE: Conductor send/steer: the remote text goes after -- (T-3955)
LESSON: Free text on a built command line goes after a literal -- as well as being quoted: shell quoting does not stop the receiving argparse from reading a leading dash as an option.
NUMBERS: none: a correctness fix
DOCS: none: internal command construction
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/lib/sampo/bus.py, plugin/tests/test_bus.py; re-ground the plan against them before editing
## Measurements
none: a correctness fix
## Lessons
- Free text on a built command line goes after a literal -- as well as being quoted: shell quoting does not stop the receiving argparse from reading a leading dash as an option.
## Plan gaps
- failed first: step 1 Red first in plugin/tests/test_bus.py: copy test_send_to_one_remote_calls_only_that_remote_and_an_u…
## Files touched
- plugin/lib/sampo/bus.py
- plugin/tests/test_bus.py
