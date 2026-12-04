---
id: T-4514
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-12T18:47:53Z
updated: 2026-11-14T02:40:14Z
builder_model: haiku
base: 28ba534e77722cf9e793b3a87fb94e3ce689e5a9
base_tree: 5336bf3d0274bc0d266720f6a2bfe02c418ddeeb
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T00:01:15Z
plan0_scope: []
inferred_deps: [T-4507]
inferred_why: T-4507: named in its request
builder_returned: 2026-11-13T07:27:42Z
lane_stop: merged 2026-11-13T09:55:19Z
lane_verified: f562b88cf79044a4469c57ab14cd9139991decbb
verified: strong
unproven: [docs]
---
# FIX: a builder that starts a long check twice by mistake cannot stop the copy (no stop…
## Raw request
> FIX: a builder that starts a long check twice by mistake cannot stop the copy (no stop tool) and both run to the end: T-4507's builder did it twice in one lane, and ran the full affected check its brief told it not to. sampo check refuses a second run of the same check on the same tree while one is running and prints the first one's log path; and the lane brief's 'targeted modules only' line is enforced by the check itself in a lane under load
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] in a builder lane (a worktree whose task has a lane brief), sampo check --affected and the full sampo check started by the builder are refused with one line saying the main thread runs it at accept in the one-at-a-time queue and naming the targeted form to run instead; the accept check's own run (SAMPO_LANE_CHILD) and a run from the main thread are not refused — verify with `python3 plugin/tests/run.py test_builder_wide_check`
- [x] a second sampo check of the same kind on the same tree while one is running is refused with the first one's pid and log path — verify with `python3 plugin/tests/run.py test_builder_wide_check -k second`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_builder_wide_check.py; find how sampo check knows it runs in a lane (p.lane) and how the accept check marks its own run (SAMPO_LANE_CHILD in train._run_check); the refusal goes where sampo check parses --affected; the builder contract in plugin/agents/fm-builder.md says the same in one line; a running check is found by a pid file or flock beside the lane's check state, never by a process-list pattern
## Resume here
<!-- auto -->
- 2026-11-13T07:06:33Z steps 1/1 done
- git: worktree-agent-a1f727d29819f35cd; 37 uncommitted: MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/ops-3.md, plugin/agents/fm-builder.md, plugin/hooks/hooks.json, plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py
- touched since last checkpoint: plugin/tests/test_builder_wide_check.py, ~/.cache/claude-ops/scripts/train_12.sh, MASTER.md, docs/map/files-lib-1.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/ops-3.md, plugin/agents/fm-builder.md, plugin/hooks/hooks.json, plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py
## Docs impact
plugin/agents/fm-builder.md (the builder contract)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · (no output) [ran] [tree 5bb047a889de] [world c30dcdb9a4] (2026-11-13T00:11:12Z)
- (step 1) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · (no output) [ran] [tree 5bb047a889de] [world c30dcdb9a4] (2026-11-13T00:11:12Z)
- (step 1) `python3 plugin/tests/test_builder_wide_check.py` → exit 0 · Ran 10 tests in 3.494s / OK [ran] [tree 429013b0826d] [world c30dcdb9a4] (2026-11-13T00:13:24Z)
- (audit intent) `read the refusal and the contract change against three builders running the wide check on 2026-11-12` → the builder contract now says own modules only and that accept runs the affected check; in a lane the wide check is refused unless it is the accept check's own run, a --hold run or --main-thread [tree 429013b0826d] (2026-11-13T00:13:54Z)
- (audit edge) `read the claim for a dead holder, an unreadable claim and an unwritable folder` → a dead holder's flock is gone so nothing is blocked; an unreadable claim still refuses with less detail; an unwritable folder runs unclaimed [tree 429013b0826d] (2026-11-13T00:13:54Z)
- (audit adversary) `asked whether the refusal can stop the land's own checks or be dodged` → the accept check carries its own marker and the train's gate does not run in a builder lane; --main-thread is an honest-use flag, said in the report [tree 429013b0826d] (2026-11-13T00:13:54Z)
- (step 1) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 8 at a time; slowest: ContractText 0s; cpu 3.0 s); 9 more green in the cache / OK [ran] [tree 86919661236a] [world c30dcdb9a4] (2026-11-13T03:46:15Z)
- (audit intent) `read _builder_check_deny at tip cff13e2ea against the train's red (the first form refused every sampo check run in any lane, tests' fixtures included)` → the refusal is now a PreToolUse check keyed on the payload's agent_id and an fm-builder agent_type; the CLI in a lane is never refused; the second same-kind check claim stays [tree df84b596fe99] (2026-11-13T03:53:42Z)
- (audit edge) `read the command parsing for quiet wrappers, check add/rm/list, help, and a payload with no agent_id or another agent type` → setup verbs and help pass; the main thread, reviewers and headless runs pass; a check hidden in an evidence --run string or a script is not seen (said in the report) [tree df84b596fe99] (2026-11-13T03:53:42Z)
- (audit adversary) `asked what happens if Claude Code sends no agent_type on a subagent's PreToolUse payload` → the hook then never refuses (fails open) and the contract text and the claim still stand; the live payload shape is unconfirmed and is the weakest link [tree df84b596fe99] (2026-11-13T03:53:43Z)
- (audit intent) `read _builder_check_deny at tip cff13e2ea against the train's red (the first form refused every sampo check run in any lane, tests' fixtures included)` → the refusal is now a PreToolUse check keyed on the payload's agent_id and an fm-builder agent_type; the CLI in a lane is never refused; the second same-kind check claim stays [tree efd8c2798f89] (2026-11-13T04:54:06Z)
- (audit edge) `read the command parsing for quiet wrappers, check add/rm/list, help, and a payload with no agent_id or another agent type` → setup verbs and help pass; the main thread, reviewers and headless runs pass; a check hidden in an evidence --run string or a script is not seen (said in the report) [tree efd8c2798f89] (2026-11-13T04:54:06Z)
- (audit adversary) `asked what happens if Claude Code sends no agent_type on a subagent's PreToolUse payload` → the hook then never refuses (fails open) and the contract text and the claim still stand; the live payload shape is unconfirmed and is the weakest link [tree efd8c2798f89] (2026-11-13T04:54:07Z)
- (audit intent) `read the merged builder contract at tip 7bac9f579 against T-4511's landed gate line (the two contradicted: one told a builder to run the affected check unpiped, the other never to run it)` → one contract stands: a builder never runs the wide check, and the no-pipe rule with its reason is kept for the evidence command a builder does run; the hook refusal keyed on agent_id and the fm-builder type is unchanged from cff13e2ea [tree 1ac09bf05917] (2026-11-13T07:32:34Z)
- (audit edge) `read the changed BriefShowsTheUnpipedGate for the brief's prose header that names sampo check --affected without telling anyone to run it` → the assertion looks at backticked commands only, so the header passes and a backticked gate command outside a Never-run line fails; T-4511's refusal tests and hooks._gate_pipe_deny are untouched and still serve the main thread [tree 1ac09bf05917] (2026-11-13T07:32:35Z)
- (audit adversary) `asked how a builder still gets a wide check through` → by putting it inside evidence --run, which the hook does not parse, and the hook fails open when the payload has no agent type; both are named as the weakest link and stay as contract text; the builder ran the eleven modules uncached at the tip: 829 tests, OK [tree 1ac09bf05917] (2026-11-13T07:32:35Z)
- (audit intent) `merged the trunk's revert of T-4511 into the lane myself at tip e9bb319ab and read the result` → the builder contract keeps one rule per command: never the wide check, own evidence command unpiped with the reason; T-4511's refusal text is gone with the revert and its test class is removed; the hook refusal keyed on agent_id and the fm-builder type is unchanged from cff13e2ea [tree 5336bf3d0274] (2026-11-13T08:36:36Z)
- (audit edge) `read the kept BriefShowsTheUnpipedGate for the brief's prose header that names sampo check --affected without telling anyone to run it` → the assertion looks at backticked commands only, so the header passes and a backticked gate command outside a Never-run line fails [tree 5336bf3d0274] (2026-11-13T08:36:37Z)
- (audit adversary) `asked how a builder still gets a wide check through, and whether the revert's reason (a refusal that says fm) can come back through this lane` → a wide check inside evidence --run is not parsed and the hook fails open with no agent type (both captured, T-4546); the lane's own refusal line says sampo and test_sampo_spelling is green here. I ran test_builder_wide_check, test_piped_gate_hint, test_sampo_spelling, test_lanes, test_accept_check, test_hooks and the six repo-shape modules uncached at the merged tree: 1098 tests, OK [tree 5336bf3d0274] (2026-11-13T08:36:37Z)
- `python3 plugin/tests/run.py test_builder_wide_check` → ✗ exit 1 · Ran 10 tests in 126.1s (3 jobs, 8 at a time; slowest: SecondCheck 121s, BuilderHook 2s, ContractText 0s; cpu 7.1 s) / FAILED (3 classes: test_builder_wide_check.SecondCheck, test_builder_wide_check.BuilderHook, test_builder_wide_check.ContractText) (start tree + this task's tests) [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:15:33Z)
- `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · Ran 0 tests in 2.4s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 10 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:15:33Z)
- (ac 1) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · Ran 0 tests in 2.3s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 10 more green in the cache / OK [ran] [tree 20ac2b5363b2] [world c30dcdb9a4] (2026-11-14T02:39:49Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_wide_check -k second` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 8 at a time; slowest: SecondCheck 1s; cpu 1.0 s) / OK [ran] [tree 20ac2b5363b2] [world c30dcdb9a4] (2026-11-14T02:39:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9bb319ab)` → as recorded before the merge, after lane tip e9bb319ab [tree 20ac2b5363b2] (2026-11-14T02:39:49Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9bb319ab)` → as recorded before the merge, after lane tip e9bb319ab [tree 20ac2b5363b2] (2026-11-14T02:39:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9bb319ab)` → as recorded before the merge, after lane tip e9bb319ab [tree 20ac2b5363b2] (2026-11-14T02:39:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e9bb319ab)` → as recorded before the merge, after lane tip e9bb319ab [tree 20ac2b5363b2] (2026-11-14T02:39:49Z)
## Log
- 2026-11-12T18:47:53Z created
- 2026-11-13T00:00:44Z planned: it has criteria and steps
- 2026-11-13T00:00:45Z set status=planned
- 2026-11-13T00:00:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4514.builder.md
- 2026-11-13T00:01:15Z focused
- 2026-11-13T00:01:15Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T00:13:39Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-13T00:13:55Z check started on fcb9b6421 (pid 2054532, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4514.log)
- 2026-11-13T00:13:55Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-13T01:47:12Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 475 affected test module(s), failing test_accept_check.NamedTask, test_bench_swe.SweBench, test_docs.MasterShape, test_docs.PluginFiles, test_fast_equiv.Passthrough, test_lane_train.SlotPriority, test_nice_runs.NiceRuns, test_run.EnvClassified, 1 left out; blamed: it changed plugin/tests/test_accept_check.py, the failing test
                                ~~~~~~~~~~^^^^^^^^^^
      File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
        return _default_decoder.decode(s)
               ~~~~~~~~~~~~~~~~~~~~~~~^^^
      File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
        obj, end = self.raw_decode(s, idx=_w(s, 0).end())
                   ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
      File "/usr/lib/python3.14/json/decoder.py", line 363, in raw_decode
        raise JSONDecodeError("Expecting value", s, err.value) from None
    json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.729s
    
    FAILED (errors=1)
- 2026-11-13T02:34:13Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 475 affected test module(s), failing test_accept_check.NamedTask, test_docs.MasterShape, test_docs.PluginFiles, test_fast_equiv.Passthrough, test_lane_train.SlotPriority, test_nice_runs.NiceRuns, test_run.EnvClassified, test_ship.Ship; blamed: it changed plugin/tests/test_accept_check.py, the failing test
                                ~~~~~~~~~~^^^^^^^^^^
      File "/usr/lib/python3.14/json/__init__.py", line 352, in loads
        return _default_decoder.decode(s)
               ~~~~~~~~~~~~~~~~~~~~~~~^^^
      File "/usr/lib/python3.14/json/decoder.py", line 345, in decode
        obj, end = self.raw_decode(s, idx=_w(s, 0).end())
                   ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
      File "/usr/lib/python3.14/json/decoder.py", line 363, in raw_decode
        raise JSONDecodeError("Expecting value", s, err.value) from None
    json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
    
    ----------------------------------------------------------------------
    Ran 2 tests in 0.607s
    
    FAILED (errors=1)
- 2026-11-13T03:46:27Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-13T05:25:04Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 479 affected test module(s), failing test_rename_scan.PluginIds; blamed: the failure output names plugin/tests/test_builder_wide_check.py
    -  '{"agent_id": "a42cb51b932d2222a", "agent_type": "foreman:fm-reviewer"},',
    -  'plugin/tests/test_builder_wide_check.py:67:                        '
    -  '{"agent_type": "foreman:fm-builder"}):  # a builder type without an agent_id '
    -  "is no subagent's"] : 3 lines write an old plugin namespace or id (sampo: and sampo@sampo now; a reader takes both via c.NAMESPACES): ['plugin/tests/test_builder_wide_check.py:53:        return self.pre(cmd, agent_id="a42cb51b932d1111a", agent_type="foreman:fm-builder")', 'plugin/tests/test_builder_wide_check.py:66:            for ids in ({}, {"agent_id": "a42cb51b932d2222a", "agent_type": "foreman:fm-reviewer"},', 'plugin/tests/test_builder_wide_check.py:67:                        {"agent_type": "foreman:fm-builder"}):  # a builder type without an agent_id is no subagent\'s']
    
    ----------------------------------------------------------------------
    Ran 4 tests in 0.088s
    
    FAILED (failures=1)
    
      failed class: test_rename_scan.PluginIds
    
    Ran 9305 tests in 1155.7s (4125 jobs, 8 at a time; slowest: Worker 119s, Rendered 112s, KeptArm.test_kept_arm_two_runs_that_differ_in_a_stamp_are_not_paired_and_it_says_which 92s; cpu 5167.6 s; waited 482 s for a slot)
    
    FAILED (1 classes: test_rename_scan.PluginIds)
- 2026-11-13T07:27:42Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-13T09:55:19Z merged worktree-agent-a1f727d29819f35cd in merge train
- 2026-11-13T10:02:13Z verified: the full suite is green on b874db70a, which contains f562b88cf
- 2026-11-14T01:00:37Z land: close refused: T-4514 not finished, nothing ran:; no red→green proof: sampo task prove T-4514 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4514 --run "<test cmd>", both times), or say why there is none (sampo task set T-4514 --section "Regression test" --text "none: <why>"); its lane is kept @ 67acf8c01f9b e9bb319ab 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4514 not finished, nothing ran:; no red→green proof: sampo task prove T-4514 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4514 --run "<test cmd>", both times), or say why there is none…
- 2026-11-14T02:40:03Z done
- 2026-11-14T02:40:07Z committed 7a5949a79 (1 file)
- 2026-11-14T02:40:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1f727d29819f35cd
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- decision 2026-11-11: [outward] The machine-wide pause I set by mistake (bare sampo pause, 23:47 and again 00:49) was removed by my own new test's late cleanup (T-4196: a…
## Close fields
CHANGELOG: A builder agent's own sampo check --affected or full check is refused by the PreToolUse hook (keyed on its agent id and builder type; the main thread, the train and tests are never refused), and a second same-kind check on one tree is refused with the first one's pid and log (T-4514)
TITLE: Builder agents' wide checks are refused at the hook; a second same-kind check is refused (T-4514)
LESSON: a refusal keyed on where a command runs also hits every caller that runs there; key it on what only the unwanted caller carries.
NUMBERS: 2026-11-12: three builders each doubled a 30 to 50 minute run.
DOCS: plugin/agents/fm-builder.md (the builder contract)
## Measurements
2026-11-12: three builders each doubled a 30 to 50 minute run.
## Lessons
- a refusal keyed on where a command runs also hits every caller that runs there; key it on what only the unwanted caller carries.
## Files touched
- plugin/tests/test_builder_wide_check.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/tests/run.py
- plugin/tests/test_run.py
- plugin/agents/fm-builder.md
- plugin/tests/test_lanes.py
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/hooks.py
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/ops-3.md
- plugin/hooks/hooks.json
- plugin/lib/sampo/big.py
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/profile.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/smith.py
- plugin/lib/sampo/steermeter.py
- plugin/skills/intake/references/planning.md
- plugin/tests/test_accept_harness.py
- plugin/tests/test_big_plan.py
- plugin/tests/test_big_run.py
- plugin/tests/test_code.py
- plugin/tests/test_code_gate.py
