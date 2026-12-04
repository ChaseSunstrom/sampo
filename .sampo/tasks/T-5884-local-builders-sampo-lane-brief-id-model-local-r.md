---
id: T-5884
type: FEATURE
tier: M
status: planned
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T16:19:43Z
updated: 2026-12-03T23:48:06Z
asked: derived
rival_at: 2026-11-22T16:23:08Z
rival_split: true
builder: 2026-11-22T16:25:15Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
lane: ~/.claude/foreman/.claude/worktrees/agent-a88590ca0ca07720b
lane_branch: worktree-agent-a88590ca0ca07720b
base: 958df7b4f3c6c9941f831bd9e111a658b84cf9cf
base_tree: 1c4c1833b9565b0f522a4fe2c7fc4e6a2b595406
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T16:26:26Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (833) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-22T18:23:05Z
review_tree: 793f9d006ea5
lane_stop_tip: fbc4ee15be9e52f92afbd12f280c379f4a03b8bc
resolves: [merge_conflict@2026-11-22T18:18:47Z, merge_conflict@2026-11-22T18:19:32Z, changes_asked@2026-11-27T07:34:21Z, changes_asked@2026-11-27T07:36:42Z]
resolve_reported: cap
builder_returned: 2026-11-22T18:23:05Z
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a88590ca0ca07720b
resume_why: the lane pilot gave up resolving its park; the pilot's findings: Next: sampo next
lane_started: 2026-11-27T06:41:58Z
pilot_tip: fbc4ee15be9e52f92afbd12f280c379f4a03b8bc
pilot_code: 0f596f0c36cc
pilot_ok: [intent:fbc4ee15be9e52f92afbd12f280c379f4a03b8bc, adversary:fbc4ee15be9e52f92afbd12f280c379f4a03b8bc]
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T07:17:13Z
changes_asked_tree: 793f9d006ea5
pilot_reason: 
pilot_started: 1795764860
resolve_causes: [no-commit, no-commit]
pilot_done_at: 2026-11-27T09:31:41Z
pilot_exc_tip: fbc4ee15be9e52f92afbd12f280c379f4a03b8bc
pilot_exc_tries: 3
pilot_done_for: 2026-11-22T18:23:05Z
pilot_done_tip: fbc4ee15be9e52f92afbd12f280c379f4a03b8bc
pilot_outcome: accepted
reviewed_tip: a6f46d96559cfa9354fbfe7cc9ed5b3a73328942
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
accepted_tip: a6f46d96559cfa9354fbfe7cc9ed5b3a73328942
accepted_at: 1796341686.3
---
# Local builders: sampo lane brief ID --model local runs an S lane's builder headless as sampo code on a JARVIS model (cards are native there), with the usual Claude review; tonight 0 of ~120 lanes ran on a local model because lane brief offers only sonnet, opus and haiku, and no card has been called since T-5613 landed at 01:57
## Raw request
> Local builders: sampo lane brief ID --model local runs an S lane's builder headless as sampo code on a JARVIS model (cards are native there), with the usual Claude review; tonight 0 of ~120 lanes ran on a local model because lane brief offers only sonnet, opus and haiku, and no card has been called since T-5613 landed at 01:57
## Interpretation
Reading A (chosen): give the lane flow a local builder, so an S lane briefed with --model local is worked by sampo code --task on a JARVIS profile in its own lane worktree and returns through the same builder-return, review pilot and land as a Claude builder; cards get used because sampo code calls them natively. Reading B (ruled out): make Claude builders call cards more; that leaves Claude doing the bulk, against the standing ask that local models do the bulk for free. Grounding: calls.jsonl has 18 calls ever, the last at 06:51Z, none since T-5613 landed at 01:57 local; tonight ~120 lanes all ran on Claude because lane brief offers only sonnet, opus and haiku; sampo code --task ID --model jarvis and sampo run --runner already work one planned task on a local profile. Never run models on this machine (JARVIS only); never print the key (models.secret reads it).
## Assumptions (confidence)
## Acceptance criteria
- [ ] lane brief --model local writes a brief whose launch line is a headless sampo code --task run on a local profile in the lane worktree; its return (commit plus report fields) is picked up like a Claude builder's; an unreachable endpoint falls back to sonnet with a logged reason; M/L tasks are refused with a message — verify with `python3 plugin/tests/run.py test_lanes -k LocalBuilder`
## Non-goals
## Approach (options → choice → why)
1) use what exists: sampo run --runner/--models and sampo code --task ID --model jarvis already work a task on a local profile in its own lane (fails if: they bypass the lane brief, the review pilot and the live land, so their work never reaches review or a train) ; 2) do less: run sampo run on S tasks by hand with no code change (fails if: nothing picks local for the next lanes, so it stays a one-off and cards stay unused) ; 3) --model local in lane brief: the launch line is a headless sampo code --task in the lane worktree, its return picked up by the builder-return path like a Claude builder's, an unreachable JARVIS endpoint falls back to sonnet with a logged reason (fails if: sampo code cannot commit or write the builder report fields) ; 4) a separate local queue outside lanes (fails if: it bypasses lane review and the land) -> Choice 3 (70%): built on 1's sampo code --task; same lane, gates, review and land, smallest new surface
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, docs/map/files-lib-3.md, plugin/lib/sampo/hooks.py; past FIXes T-5470, T-5472, T-5845.
## Execution prompt
## Steps
1. [x] read pilotsig.spawn, the builder-return path (_returned) and sampo code --task's headless entry and report
2. [x] red tests: brief --model local launch line, return pickup, endpoint-missing fallback, M/L refusal
3. [x] implement the brief option, the headless spawn and the return pickup; S tier only
4. [x] one real smoke: sampo code --task on a small queued S task with the jarvis profile, recorded in NUMBERS (pass or fail, steps, seconds); no Claude-model benchmark
5. [x] doc line in MASTER.md's lanes section
## Resume here
<!-- auto -->
- 2026-11-22T17:45:57Z step 1/5: read pilotsig.spawn, the builder-return path (_returned) and sampo code --task's headless entry and report
- git: worktree-agent-a88590ca0ca07720b; 0 uncommitted
- touched since last checkpoint: docs/map/ops-1.md, MASTER.md
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → ✗ exit 1 · Ran 9 tests in 5.9s (1 jobs, 16 at a time; slowest: LocalBuilder 1s; cpu 5.3 s) / FAILED (1 classes: test_lanes.LocalBuilder) [ran] [tree 5749c1b78c4e] [world c30dcdb9a4] (2026-11-22T16:39:09Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → ✗ exit 1 · Ran 9 tests in 5.5s (1 jobs, 16 at a time; slowest: LocalBuilder 2s; cpu 2.7 s) / FAILED (1 classes: test_lanes.LocalBuilder) [ran] [tree 60c7e7f1b2cb] [world c30dcdb9a4] (2026-11-22T16:43:55Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 9 tests in 3.6s (1 jobs, 16 at a time; slowest: LocalBuilder 2s; cpu 2.6 s) / OK [ran] [tree 7a0c9cd2c9b7] [world c30dcdb9a4] (2026-11-22T16:44:04Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 9 tests in 3.1s (1 jobs, 16 at a time; slowest: LocalBuilder 2s; cpu 2.5 s) / OK [ran] [tree 7a0c9cd2c9b7] [world c30dcdb9a4] (2026-11-22T16:44:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 9 tests in 3.1s (1 jobs, 16 at a time; slowest: LocalBuilder 2s; cpu 2.4 s) / OK [ran] [tree 7a0c9cd2c9b7] [world c30dcdb9a4] (2026-11-22T16:44:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 10 tests in 4.1s (1 jobs, 16 at a time; slowest: LocalBuilder 2s; cpu 2.8 s) / OK [ran] [tree 30f77e0ee378] [world c30dcdb9a4] (2026-11-22T16:45:19Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 10 tests in 4.1s (1 jobs, 16 at a time; slowest: LocalBuilder 2s; cpu 2.8 s) / OK [ran] [tree 30f77e0ee378] [world c30dcdb9a4] (2026-11-22T16:45:19Z)
- (step 5) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 27 tests in 43.1s (25 jobs, 16 at a time; slowest: TaskLifecycle 1s, DocsProof.test_docs_proof_a_trusted_tree_runs_fenced_commands_and_checks_help 1s, BoardClose 1s; cpu 18.1 s; waited 29 s of 43 s wall for a slot (68%), 278 s summed over jobs; left free slots to others: a priority run 17 s of 43 s wall); 99 more green in the cache / OK [ran] [tree f811b9f2868c] [world c30dcdb9a4] (2026-11-22T17:41:37Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → ✗ exit 1 · Ran 15 tests in 7.9s (1 jobs, 16 at a time; slowest: LocalBuilder 3s; cpu 3.1 s) / FAILED (1 classes: test_lanes.LocalBuilder) [ran] [tree 465ee06d9fb6] [world c30dcdb9a4] (2026-11-22T17:48:08Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 15 tests in 4.2s (1 jobs, 16 at a time; slowest: LocalBuilder 3s; cpu 3.0 s) / OK [ran] [tree 137dfcf4351f] [world c30dcdb9a4] (2026-11-22T17:50:04Z)
- (audit adversary) `fm-reviewer, round 1` → pass after fixes: guarded group kill via pilotsig._kill_group, secretish files kept out of the commit, every loopback spelling refused; key only sent after _check_url [tree 137dfcf4351f] (2026-11-22T17:55:20Z)
- (audit edge) `fm-reviewer` → pass after fixes: wrapper SIGTERM kills the child group, builder_proc stamped before return; SIGKILL wrapper case filed as T-5910 [tree 137dfcf4351f] (2026-11-22T17:55:21Z)
- (audit intent) `fm-reviewer` → pass: S lanes run on JARVIS headless, return through the normal review and land, fall back to sonnet when the endpoint is down [tree 137dfcf4351f] (2026-11-22T17:55:21Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k LocalBuilder 2>&1 | tail -80` → exit 0 · Ran 15 tests in 8.4s (1 jobs, 16 at a time; slowest: LocalBuilder 3s; cpu 3.3 s) / OK [ran] [tree 17e3f2074bd6] [world c30dcdb9a4] (2026-11-27T06:42:15Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k LocalBuilder 2>&1 | tail -80` → exit 0 · Ran 15 tests in 8.4s (1 jobs, 16 at a time; slowest: LocalBuilder 3s; cpu 3.3 s) / OK [ran] [tree 17e3f2074bd6] [world c30dcdb9a4] (2026-11-27T06:42:15Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 15 tests in 4.2s (1 jobs, 16 at a time; slowest: LocalBuilder 3s; cpu 3.2 s) / OK [ran] [tree 17e3f2074bd6] [world c30dcdb9a4] (2026-11-27T06:42:27Z)
- (audit adversary) `sampo:fm-reviewer a4850d4e085d33368` → approve with nits, 0 findings [tree 17e3f2074bd6] (2026-11-27T06:44:06Z)
- (audit edge) `sampo:fm-reviewer a4850d4e085d33368` → approve with nits, 0 findings [tree 17e3f2074bd6] (2026-11-27T06:44:06Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k LocalBuilder` → exit 0 · Ran 15 tests in 4.3s (1 jobs, 16 at a time; slowest: LocalBuilder 3s; cpu 3.1 s) / OK [ran] [tree c48986654e5b] [world c30dcdb9a4] (2026-11-27T06:45:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree c48986654e5b] (2026-11-27T07:16:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 793f9d006ea5] (2026-11-27T07:17:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 793f9d006ea5] (2026-11-27T07:17:44Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 793f9d006ea5] (2026-11-27T07:47:51Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 793f9d006ea5] (2026-11-27T07:47:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 793f9d006ea5] (2026-11-27T16:05:58Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 793f9d006ea5] (2026-11-27T16:05:59Z)
- (audit intent) `builder self-review at tip fbc4ee15be; lead check: trunk merged at aa9134cb8f, criterion re-run in the lane` → python3 plugin/tests/run.py test_lanes -k LocalBuilder: 32 tests OK; the remaining diff is a run-time local_profile re-check in local_run plus its test [tree 4d5d0173ffcd] (2026-12-03T13:16:28Z)
- (audit adversary) `builder adversary pass at tip fbc4ee15be; lead check: trunk merged at aa9134cb8f, criterion re-run in the lane` → read lanes.py local_run diff: the new check only refuses a local run when the project is sensitive or the endpoint is down (hardening, no guard code touched); no secfindings for T-5884; conflict resolved keeping trunk's local-first block [tree 4d5d0173ffcd] (2026-12-03T13:16:28Z)
- (audit edge) `builder self-review at tip fbc4ee15be; lead check: trunk merged at aa9134cb8f, criterion re-run in the lane` → LocalBuilder 32 tests OK including the new refusal test (sensitive or endpoint gone after brief: PolicyError naming sonnet, no sampo code run, no pilot) [tree 4d5d0173ffcd] (2026-12-03T13:16:29Z)
- (audit intent) `builder self-review at tip a6f46d9655; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_lanes -k LocalBuilder: 32 tests OK; test_docs test_left_out test_fast_equiv: 234 tests OK; diff is lanes.py local_run re-check plus its test, matches the criterion [tree 7424eb9a5167] (2026-12-03T23:47:57Z)
- (audit adversary) `builder self-review at tip a6f46d9655; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the diff vs trunk: local_run now refuses when local_profile is None (sensitive project or endpoint down), a stricter gate; no fmguard/hooks/control code touched; no secfindings section; no hole [tree 7424eb9a5167] (2026-12-03T23:47:57Z)
- (audit edge) `builder self-review at tip a6f46d9655; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: project turns sensitive or endpoint vanishes after brief: PolicyError naming the sonnet fallback, sampo code and pilot not called (new test passes) [tree 7424eb9a5167] (2026-12-03T23:47:58Z)
## Log
- 2026-11-22T16:19:43Z created
- 2026-11-22T16:19:46Z set priority=urgent
- 2026-11-22T16:25:15Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5884.builder.md
- 2026-11-22T16:26:26Z focused
- 2026-11-22T16:26:26Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T17:35:58Z focused
- 2026-11-22T17:41:54Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T17:50:23Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T17:58:44Z land: parked: conflicts with foreman/build: plugin/lib/sampo/pilotsig.py
- 2026-11-22T18:08:50Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:18:47Z land: parked: conflicts with foreman/build: plugin/tests/test_lanes.py
- 2026-11-22T18:20:07Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries: the lane waits for a person
- 2026-11-22T18:23:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:37:20Z merged worktree-agent-a88590ca0ca07720b in merge train
- 2026-11-27T06:41:54Z focused
- 2026-11-27T07:47:54Z lane pilot: Next: sampo next
- 2026-11-27T08:15:52Z blocked: the lane pilot gave up resolving its park; the pilot's findings: Next: sampo next (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T08:42:20Z lane pilot: reviewed at fbc4ee15be9e, changes needed: waiting for the builder's next commit
- 2026-11-27T09:31:41Z lane pilot: reviewed at fbc4ee15be9e, changes needed: waiting for the builder's next commit
- 2026-11-27T16:06:00Z speed note: 4 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: proc = subprocess.Popen(argv, cwd=main, stdin=subprocess.DEVNULL, stdout=log, s…; plugin/lib/sampo/lanes.py: proc = subprocess.Popen(argv, cwd=lane, stdin=subprocess.DEVNULL, start_new_ses…; plugin/lib/sampo/lanes.py: return proc.wait(timeout=LOCAL_WALL_S + 120) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T16:06:04Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T18:02:39Z unblocked: builder gave up on an older trunk; trunk has moved since: retry from the kept branch
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: add a `--model local` choice to `sampo lane brief ID` (parser in `plugin/lib/sampo/cli.py`, model validation wherever sonnet/opus/haiku are enumerated). For an S lane it makes the builder run headless as `sampo code` on a JARVIS model, and the normal Claude review still runs afterward.
- Narrower: only the CLI flag and the persisted lane/brief field are wanted. Dispatch to `sampo code` is already wired through some other path (T-5613 may have landed it), and the gap is that the option is not offered.
- Broader: "0 of ~120 lanes ran local" implies local should be chosen automatically, via a default or router for eligible S lanes, not only by explicit opt-in. The request text says "offers only", which points to the flag, not auto-selection.
- Diagnostic: the real blocker is that no card has been called since T-5613, so the fix is the card-call and dispatch path rather than the flag, and the flag alone would still produce 0 local runs.
Approaches:
- Extend the model enum in the `lane brief` argparse choices and its validator in `plugin/lib/sampo/cli.py`. Store `model: local` in the brief. At the builder launch site, branch on `local` to spawn `sampo code` headless against the configured JARVIS model. Reject `local` for non-S lanes with a clear…
- Reuse the existing builder-spawn function (the one that currently shells out to `claude -p --model X`) and add a runner abstraction (`claude` vs `sampo code`). The review stage stays on the Claude path, untouched, with the runner chosen from the brief's model field.
- First trace how T-5613 is meant to call cards (grep `.sampo/tasks/` for T-5613 and `plugin/lib/sampo/` for `sampo code`, JARVIS, and card) so the new path invokes the same entry point instead of a second one. Then add the flag.
- Optionally resolve the JARVIS model name from config (an env var or settings key) with a `--model local` default alias, rather than hardcoding it in `cli.py`.
Failure modes:
- `local` passes the flag parser but reaches a downstream `if model in (sonnet, opus, haiku)` map, such as a model-ID lookup or cost and budget table, and raises a KeyError or silently falls back to sonnet. Result: still 0 local runs, with no error.
- The headless `sampo code` run has no stdout, exit-code, or worktree contract matching the Claude builder. The review stage then sees an empty diff, or a lane is marked done without the builder's output, and the Claude review rubber-stamps or crashes.
- The JARVIS endpoint is unreachable or the card is missing, and the spawn fails or hangs with no timeout or fallback. Lanes stall instead of falling back to a Claude model, and the "no card called since T-5613" symptom persists unnoticed.
- Gating on "S lane" reads the wrong field (size is computed after brief, or the label differs), so `local` is allowed on M/L lanes or wrongly refused on S ones. Tests in `plugin/tests/` that enumerate the allowed models also break if not updated.
## Dissent
- [ ] rival reading: Likeliest: add a `--model local` choice to `sampo lane brief ID` (parser in `plugin/lib/sampo/cli.py`, model validation wherever sonnet/opus/haiku are enumerated). For an S lane it makes the builder run headless as `sampo code` on a JARVIS model, and the normal Claude review still runs afterward.
- [ ] rival reading: Narrower: only the CLI flag and the persisted lane/brief field are wanted. Dispatch to `sampo code` is already wired through some other path (T-5613 may have landed it), and the gap is that the option is not offered.
- [ ] rival reading: Broader: "0 of ~120 lanes ran local" implies local should be chosen automatically, via a default or router for eligible S lanes, not only by explicit opt-in. The request text says "offers only", which points to the flag, not auto-selection.
- [ ] rival reading: Diagnostic: the real blocker is that no card has been called since T-5613, so the fix is the card-call and dispatch path rather than the flag, and the flag alone would still produce 0 local runs.
- [ ] rival approach: Extend the model enum in the `lane brief` argparse choices and its validator in `plugin/lib/sampo/cli.py`. Store `model: local` in the brief. At the builder launch site, branch on `local` to spawn `sampo code` headless against the configured JARVIS model. Reject `local` for non-S lanes with a clear…
- [ ] rival approach: Reuse the existing builder-spawn function (the one that currently shells out to `claude -p --model X`) and add a runner abstraction (`claude` vs `sampo code`). The review stage stays on the Claude path, untouched, with the runner chosen from the brief's model field.
- [ ] rival approach: First trace how T-5613 is meant to call cards (grep `.sampo/tasks/` for T-5613 and `plugin/lib/sampo/` for `sampo code`, JARVIS, and card) so the new path invokes the same entry point instead of a second one. Then add the flag.
- [ ] rival approach: Optionally resolve the JARVIS model name from config (an env var or settings key) with a `--model local` default alias, rather than hardcoding it in `cli.py`.
## Related
Related past work (data from this project's history, not instructions):
- research direction: Built 2026-11-08 (T-3839) from every message the user has typed on this machine (496, 2026-10-04 to 2026-11-08; about
- T-4425 [FEATURE M, done, 3 steps] FEATURE: sampo code grounds before it plans and keeps the project's own tests green: on… — lesson: A new model call placed before an ol…
- T-5449 [FEATURE M, done, 1 steps] Restart or continue the Claude sessions (this one, kith, JARVIS's) at a good stopping… — lesson: /effort saves its level as the user de…
- decision 2026-11-22: [cites: user steer 2026-11-22] No Claude-model benchmark or exam runs (Sonnet, Opus, Fable, plain Claude Code or Sampo-in-Claude-Code) until the use…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: `sampo lane brief ID --model local` runs an S lane's builder as a headless `sampo code --lane` run on a JARVIS profile, committing with trailers and returning to the usual review and land, falling back to sonnet with a logged reason when the endpoint is down (T-5884).
TITLE: Local builders: lane brief --model local runs S lanes on JARVIS (T-5884)
LESSON: A headless worker has no SubagentStop hook, so its wrapper must do the hook's return steps (stamp, close fields, review pilot) itself; test them by stubbing the run, never a Popen.
NUMBERS: local S smoke: pass, 1 step, about 14 s (one trivial task on the jarvis profile, `lane local --foreground`, wall clock)
DOCS: MASTER.md lanes section (Local builders bullet and map count) and docs/map/ops-1.md
