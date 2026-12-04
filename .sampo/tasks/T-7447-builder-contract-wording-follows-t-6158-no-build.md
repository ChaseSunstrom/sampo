---
id: T-7447
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-27T19:26:33Z
updated: 2026-11-28T08:51:52Z
asked: derived
base: 22c01dd33af41bddaf85ad8ad5418043ce53b025
base_tree: 0e54ff6d42bf3b55b0e6f73638333cca27f6e035
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-27T19:26:39Z
plan0_scope: []
pilot_for: 2026-11-27T23:16:08Z
review_tree: f652606f295b
pilot_tip: 074f0a798ffae3be0a857a3c75e6439bf87ef1be
pilot_code: d718e1a88781
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T23:13:22Z
changes_asked_tree: 0e87c08e7213
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-27T23:16:08Z
pilot_done_tip: 0c0e736adf8ad6e03109036dddad471ad3c0b4fc
pilot_done_at: 2026-11-28T00:11:37Z
pilot_exc_tip: 0d58e76d6cdfb3e1ebdc8b00a0e5a0da0d1ec896
pilot_exc_tries: 1
deferred_to: T-7522
deferred_tree: f652606f295b
reviewed_tip: 013977204c7a0dcb6731e0ad1ea37127ab1224d3
ptier: risky
ptier_why: sensitive: sha1(; hook, guard, schema or migration path: mods/sampo-ui/hooks/register.tsx
accepted_tip: 013977204c7a0dcb6731e0ad1ea37127ab1224d3
accepted_at: 1795824687.2
lane_stop: refused 2026-11-28T00:50:13Z
lane_stop_tip: 013977204c7a0dcb6731e0ad1ea37127ab1224d3
pilot_started: 1795814856
resolves: [merge_conflict@2026-11-27T21:27:36Z, merge_conflict@2026-11-27T21:28:10Z]
resolve_causes: [no-commit, unmerged]
resolve_shape: same-line
resolve_sides: plugin/lib/sampo/lanes.py (main L7, L397, L399-402 +83 more; lane L1194-1195, L1363-1365, L1378-1381 +3 more); plugin/tests/test_builder.py (main L213, L254; lane L213, L254); plugin/tests/test_close_fields_trailer.py (main L99-100, L103-1…
resume_why: its builder stopped with nothing running in its lane for 1.3 h and never returned (its andon: # ANDON: T-7447 merge of foreman/build, plugin/lib/sampo/lanes.py unresolved); its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-27T22:47:55Z]
builder_model: haiku
verified: strong
unproven: [docs, ui-unshot]
builder_returned: 2026-11-27T23:16:08Z
returned_tip: 074f0a798ffae3be0a857a3c75e6439bf87ef1be
---
# Builder contract wording follows T-6158: no builder trailers, lease command named (follow-up)
## Raw request
> Builder contract wording follows T-6158: no builder trailers, lease command named (follow-up)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] builder contract tests match Sampo writing the trailers — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] align the trailer contract test with fm-builder.md
## Resume here
<!-- auto -->
- 2026-11-27T19:40:08Z steps 1/1 done
- git: worktree-agent-a76b40cf13e605892; 0 uncommitted
- touched since last checkpoint: plugin/agents/fm-builder.md, plugin/tests/test_builder.py
- failures met: failed class: test_lanes.builderchores.test_the_builder_rules_name_none_of_the_bookkeepin…
## Docs impact
none: the contract text is the doc and it already names the command
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 8 at a time; slowest: ContractAsksForTrailers 0s; cpu 1.2 s) / OK [ran] [tree 9feada37e767] [world c30dcdb9a4] (2026-11-27T19:27:31Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 8 at a time; slowest: ContractAsksForTrailers 0s; cpu 1.2 s) / OK [ran] [tree 9feada37e767] [world c30dcdb9a4] (2026-11-27T19:27:31Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 8 at a time; slowest: ContractAsksForTrailers 0s; cpu 1.2 s) / OK [ran] [tree 9feada37e767] [world c30dcdb9a4] (2026-11-27T19:27:46Z)
- (audit intent) `fm audit run (findings deferred to T-7482)` → ok [tree 9ca2b0a1cc7f] (2026-11-27T21:19:22Z)
- (audit adversary) `fm audit run (findings deferred to T-7482)` → ok [tree 9ca2b0a1cc7f] (2026-11-27T21:19:23Z)
- (audit edge) `fm audit run (findings deferred to T-7482)` → ok [tree 9ca2b0a1cc7f] (2026-11-27T21:19:24Z)
- (audit operator) `fm audit run (findings deferred to T-7482)` → ok [tree 9ca2b0a1cc7f] (2026-11-27T21:19:24Z)
- (audit maintainer) `fm audit run (findings deferred to T-7482)` → ok [tree 9ca2b0a1cc7f] (2026-11-27T21:19:24Z)
- (step 1) `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ContractAsksForTrailers 0s; cpu 1.3 s) / OK [ran] [tree 8d88b6671caa] [world c30dcdb9a4] (2026-11-27T23:06:44Z)
- (audit intent) `fm-reviewer pass, research T-7447-review` → changes needed: the assertion was uncommitted (fixed by the close commit); other tasks' merged work in the lane diff (not reset: lane train lands it) [tree 8d88b6671caa] (2026-11-27T23:09:39Z)
- (audit adversary) `fm-reviewer pass, research T-7447-review` → ok: one substring assertion, no subprocess, env, path or kill code [tree 8d88b6671caa] (2026-11-27T23:09:40Z)
- (audit operator) `fm-reviewer pass, research T-7447-review` → ok: no runtime cost; the drop line is wording in the contract text [tree 8d88b6671caa] (2026-11-27T23:09:41Z)
- (audit maintainer) `self: the assertion pins the lease command in the rendered contract and fails if fm-builder.md drops it` → ok: fails without the wording; no duplicate of the T-6158 asserts [tree 8d88b6671caa] (2026-11-27T23:09:42Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T23:06:44Z [ran] [tree 8d88b6671caa] [world c30dcdb9a4] (2026-11-27T23:10:27Z)
- (audit edge) `intent, adversary, operator: fm-reviewer pass (research T-7447-review); maintainer: self, the assert fails if the drop line goes` → a substring check on rendered text; no input, TTY, resume or state path to break [tree 8d88b6671caa] (2026-11-27T23:10:27Z)
- (audit maintainer) `intent, adversary, operator: fm-reviewer pass (research T-7447-review); maintainer: self, the assert fails if the drop line goes` → test_close_fields_trailer.py fails when sampo lease drop leaves the contract [tree 8d88b6671caa] (2026-11-27T23:10:27Z)
- (audit self) `intent, adversary, operator: fm-reviewer pass (research T-7447-review); maintainer: self, the assert fails if the drop line goes` → no findings [tree 8d88b6671caa] (2026-11-27T23:10:27Z)
- `python3 plugin/tests/run.py test_close_fields_trailer -k ContractAsksForTrailers` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T23:10:27Z [ran] [tree 8d88b6671caa] [world c30dcdb9a4] (2026-11-27T23:10:58Z)
- (audit edge) `intent, adversary, operator: fm-reviewer pass (research T-7447-review); maintainer: self, the assert fails if the drop line goes` → a substring check on rendered text; no input, TTY, resume or state path to break [tree 8d88b6671caa] (2026-11-27T23:10:58Z)
- (audit maintainer) `intent, adversary, operator: fm-reviewer pass (research T-7447-review); maintainer: self, the assert fails if the drop line goes` → test_close_fields_trailer.py fails when sampo lease drop leaves the contract [tree 8d88b6671caa] (2026-11-27T23:10:58Z)
- (audit self) `intent, adversary, operator: fm-reviewer pass (research T-7447-review); maintainer: self, the assert fails if the drop line goes` → no findings [tree 8d88b6671caa] (2026-11-27T23:10:58Z)
- `sampo prove --docs` → ✗ exit 1 · · unproven site/genesis/moonshot.md: subcommand sampo demo: text in a file; a run of a documented command proves it (--yes-run) / Does not prove: that the prose is right: only that each documented command, flag or path exists or ran. [ran] [tree 4a9164b653a0] [world c30dcdb9a4] (2026-11-27T23:13:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f652606f295b] (2026-11-28T00:10:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f652606f295b] (2026-11-28T00:10:54Z)
- (audit intent) `fm audit run (findings deferred to T-7522)` → ok [tree f652606f295b] (2026-11-28T00:10:55Z)
- (audit adversary) `fm audit run (findings deferred to T-7522)` → ok [tree f652606f295b] (2026-11-28T00:10:56Z)
- (audit maintainer) `fm audit run (findings deferred to T-7522)` → ok [tree f652606f295b] (2026-11-28T00:10:57Z)
## Log
- 2026-11-27T19:26:33Z created
- 2026-11-27T19:26:39Z focused
- 2026-11-27T19:26:39Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-27T19:26:46Z focused
- 2026-11-27T20:49:07Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer with no fix round run (the lane holds uncommitted work before the fix session (plugin/lib/sampo/hooks.py): the fix commit would take it); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T21:27:35Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py, plugin/tests/test_builder.py, plugin/tests/test_close_fields_trailer.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T23:11:10Z affected tests waived: the affected set is 252 files because the lane carries merged history from other tasks; the change is one assert, its own module passes (16 OK) and the lane train's full gate covers the tree
- 2026-11-27T23:11:17Z done
- 2026-11-27T23:11:26Z committed 074f0a798 (2 files)
- 2026-11-27T23:16:08Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T00:48:22Z left out of a merge train: its merge turns the repo-shape classes red (test_smith_budget.Looking)
- 2026-11-28T00:50:13Z land: parked: its merge turns the repo-shape classes red (test_smith_budget.Looking)
- 2026-11-28T08:51:52Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a76b40cf13e605892
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-5858 [FIX S, done, 2 steps] Trunk red: test_close_fields_trailer (5 tests: close writes no CHANGELOG line from lane trailers) and test_claims lease-overlap wording — l…
- T-6161 [FIX M, active, 3 steps] Reviewers and scouts can search. The agent files list Grep and Glob, which this Claude…
- decision 2026-11-27: T-6626 stall: the lane's ANDON.md was T-6168's (one train.py::_run edit blocked by T-6300's lease), left in a lane reused for T-6626. Answered: move…
- similar finished tasks took 2–3 steps
## Regression test
none: the change is one assertion that the contract names sampo lease drop; the start tree has no such assertion, so no red run exists to record
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: the lease command was unpinned by any test; this assertion now pins it
## Lessons
- A contract test names each command a builder must run, so a dropped line fails the suite
## Files touched
- plugin/agents/fm-builder.md
- plugin/tests/test_close_fields_trailer.py
- plugin/tests/test_builder.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/hooks.py
- mods/sampo-ui/hooks/register.tsx
- mods/sampo-ui/tests/headless.test.tsx
- plugin/lib/sampo/ideas.py
- plugin/tests/state_write_pins.json
- plugin/tests/test_builder_wide_check.py
- plugin/tests/test_lane_flow.py
- plugin/tests/test_reaper.py
- plugin/tests/test_relate.py
- plugin/tests/test_release.py
- plugin/tests/test_run_memcap.py
- plugin/tests/test_state_write_inventory.py
- plugin/tests/test_suite_hygiene.py
