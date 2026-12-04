---
id: T-8283
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/prove.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/tests/test_batch.py, plugin/tests/test_surface_proof.py]
depends_on: []
source: self
created: 2026-11-29T23:25:12Z
updated: 2026-11-30T08:58:52Z
asked: derived
batch: [T-4516, T-6976]
planned_by: run-plan
rival_at: 2026-11-30T02:56:13Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
base: 809a96a9dc3f39cc9899b3e64b434d61cd2fb70e
base_tree: 77f50aeb846e8c0acfb844e829fd1ae5df404903
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-30T05:09:50Z
plan0_scope: [plugin/lib/sampo/prove.py, plugin/lib/sampo/cli.py]
builder_model: haiku
review_tree: 03129d2ca839
changes_asked: ad2a1e5e765ed46a9
changes_asked_at: 2026-11-30T05:24:13Z
changes_asked_tree: 2df6e6dd1e3a
ptier: normal
ptier_why: claimed M; 5 files; 316 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py
verified: strong
deferred_to: T-8603
deferred_tree: 03129d2ca839
reviewed_tip: fbbb034bfcd8cefcab00d6325792e1180d2276a7
accepted_tip: fbbb034bfcd8cefcab00d6325792e1180d2276a7
accepted_at: 1796017326.5
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-11-30T05:53:26Z
returned_tip: fbbb034bfcd8cefcab00d6325792e1180d2276a7
lane_stop: merged 2026-11-30T08:58:47Z
---
# Batch: FIX: T-4189's surface proof knows a sho…; Batch tasks (sampo batch) get a plan wh…
## Raw request
> T-4516: FIX: T-4189's surface proof knows a short list of commands (sampo smoke, shot, concerns show, curl, wget) plus the project's surface_commands meta: a project whose surface is a device (the JARVIS car and phone: an install, a device log, a drive) is refused until someone adds its commands. The refusal names the exact command that adds one, and Sampo proposes the project's surface commands from what its own closes have run (deploy, install, log readers), judged by a local model, not a fixed list
> T-6976: Batch tasks (sampo batch) get a plan whose criteria have no verify command: the members' own acceptance sections are empty, so every batch brief is refused until a hand plan names a test per member; the batch should derive per-member verify commands (or have the planner draft them) so a batch can be briefed with no lead turn
## Interpretation
Reading 1: do T-4516, T-6976 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8283. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4516: FIX: T-4189's surface proof knows a short list of commands (sampo smoke, shot, concerns… works — verify with `python3 plugin/tests/run.py test_surface_proof -k device_surface`
- [x] T-6976: Batch tasks (sampo batch) get a plan whose criteria have no verify command: the members'… works — verify with `python3 plugin/tests/run.py test_batch -k member_verify`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing surface_commands meta with a proposal step that reads the project's own closes; fails if: the project has no closes that ran device commands, so there is nothing to propose from. 2. do less: add the refusal text that names the exact command to add, and skip the local-model proposal; likely outcome: device projects get a clear message but are still refused. 3. draft per-member verify commands in the batch planner and check each against run.py before the plan is accepted; fails if: a drafted command names a test module that does not exist, so the gate refuses it. Choice 1 (55%): it fixes the device refusal at its source and reuses what the closes already record; the planner draft (3) is the fix for T-6976 and is taken with it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6896, T-7297, T-7702.
## Execution prompt
## Steps
1. [x] T-4516: FIX: T-4189's surface proof knows a short list of commands (sampo smoke, shot, concerns…
2. [x] T-6976: Batch tasks (sampo batch) get a plan whose criteria have no verify command: the members'…
## Resume here
<!-- auto -->
- 2026-11-30T05:23:10Z steps 2/2 done
- git: foreman/T-8283; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/tests/test_batch.py, plugin/tests/test_surface_proof.py
## Docs impact
none: the refusal text names the meta.json entry itself
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_surface_proof -k device_surface 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 8.2s (1 jobs, 16 at a time; slowest: SurfaceProof 1s; cpu 6.3 s) / FAILED (1 classes: test_surface_proof.SurfaceProof) [ran] [tree 18567b9e6acd] [world c30dcdb9a4] (2026-11-30T05:12:40Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_batch -k member_verify 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 3.0s (1 jobs, 16 at a time; slowest: BatchMemberVerify 1s; cpu 1.7 s) / FAILED (1 classes: test_batch.BatchMemberVerify) [ran] [tree 2f8896936af1] [world c30dcdb9a4] (2026-11-30T05:13:02Z)
- (ac 1) `python3 plugin/tests/run.py test_surface_proof -k device_surface 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 7.2s (1 jobs, 16 at a time; slowest: SurfaceProof 2s; cpu 2.4 s) / FAILED (1 classes: test_surface_proof.SurfaceProof) [ran] [tree 910c1cd70a32] [world c30dcdb9a4] (2026-11-30T05:14:32Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k member_verify 2>&1 | tail -40` → exit 0 · Ran 2 tests in 13.0s (1 jobs, 16 at a time; slowest: BatchMemberVerify 2s; cpu 1.9 s; waited 8 s of 13 s wall for a slot (62%), 8 s summed over jobs) / OK [ran] [tree 910c1cd70a32] [world c30dcdb9a4] (2026-11-30T05:14:47Z)
- (step 1) `python3 plugin/tests/run.py test_batch -k member_verify 2>&1 | tail -40` → exit 0 · Ran 2 tests in 13.0s (1 jobs, 16 at a time; slowest: BatchMemberVerify 2s; cpu 1.9 s; waited 8 s of 13 s wall for a slot (62%), 8 s summed over jobs) / OK [ran] [tree 910c1cd70a32] [world c30dcdb9a4] (2026-11-30T05:14:47Z)
- (ac 1) `python3 plugin/tests/run.py test_surface_proof -k device_surface 2>&1 | tail -15` → exit 0 · Ran 6 tests in 3.9s (1 jobs, 16 at a time; slowest: SurfaceProof 1s; cpu 2.1 s) / OK [ran] [tree 2df6e6dd1e3a] [world c30dcdb9a4] (2026-11-30T05:15:00Z)
- (step 2) `python3 plugin/tests/run.py test_surface_proof -k device_surface 2>&1 | tail -15` → exit 0 · Ran 6 tests in 3.9s (1 jobs, 16 at a time; slowest: SurfaceProof 1s; cpu 2.1 s) / OK [ran] [tree 2df6e6dd1e3a] [world c30dcdb9a4] (2026-11-30T05:15:00Z)
- (step 1) `python3 plugin/tests/run.py test_surface_proof -k device_surface` → exit 0 · Ran 6 tests in 2.6s (1 jobs, 16 at a time; slowest: SurfaceProof 1s; cpu 2.0 s) / OK [ran] [tree 2df6e6dd1e3a] [world c30dcdb9a4] (2026-11-30T05:20:19Z)
- (step 2) `python3 plugin/tests/run.py test_batch -k member_verify` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: BatchMemberVerify 1s; cpu 1.7 s) / OK [ran] [tree 2df6e6dd1e3a] [world c30dcdb9a4] (2026-11-30T05:20:23Z)
- `python3 plugin/tests/run.py test_batch -k member_verify` → ✗ exit 1 · Ran 2 tests in 8.4s (1 jobs, 16 at a time; slowest: BatchMemberVerify 1s; cpu 6.8 s) / FAILED (1 classes: test_batch.BatchMemberVerify) (start tree + this task's tests) [ran] [tree 2df6e6dd1e3a] [world c30dcdb9a4] (2026-11-30T05:20:46Z)
- `python3 plugin/tests/run.py test_batch -k member_verify` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: BatchMemberVerify 1s; cpu 1.7 s) / OK [ran] [tree 2df6e6dd1e3a] [world c30dcdb9a4] (2026-11-30T05:20:46Z)
- (step 1) `python3 plugin/tests/run.py test_surface_proof -k device_surface` → exit 0 · Ran 10 tests in 11.5s (1 jobs, 16 at a time; slowest: SurfaceProof 2s; cpu 2.3 s; waited 9 s of 12 s wall for a slot (74%), 9 s summed over jobs) / OK [ran] [tree 08d801907371] [world c30dcdb9a4] (2026-11-30T05:32:42Z)
- (step 2) `python3 plugin/tests/run.py test_batch -k member_verify` → exit 0 · Ran 2 tests in 3.6s (1 jobs, 16 at a time; slowest: BatchMemberVerify 1s; cpu 1.7 s) / OK [ran] [tree 08d801907371] [world c30dcdb9a4] (2026-11-30T05:32:47Z)
- (ac 1) `python3 plugin/tests/run.py test_surface_proof -k device_surface` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T05:32:42Z [ran] [tree 08d801907371] [world c30dcdb9a4] (2026-11-30T05:33:29Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k member_verify` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T05:32:47Z [ran] [tree 08d801907371] [world c30dcdb9a4] (2026-11-30T05:33:29Z)
- (audit intent) `intent+adversary+edge: one sampo:fm-reviewer pass on the audit brief; 7 findings verified and fixed test-first (4 new red tests now green), one partial (T-6976 Python-only) captured as T-8599; NUMBERS: none: the batch host adds one directory check per member with no verify, nothing timed` → refusal names the refused command as the entry; T-6976 limit captured as T-8599 [tree 08d801907371] (2026-11-30T05:33:29Z)
- (audit adversary) `intent+adversary+edge: one sampo:fm-reviewer pass on the audit brief; 7 findings verified and fixed test-first (4 new red tests now green), one partial (T-6976 Python-only) captured as T-8599; NUMBERS: none: the batch host adds one directory check per member with no verify, nothing timed` → destructive and git-push filter matches basenames and git options; draft scope rejects absolute and .. paths and quotes its parts [tree 08d801907371] (2026-11-30T05:33:29Z)
- (audit edge) `intent+adversary+edge: one sampo:fm-reviewer pass on the audit brief; 7 findings verified and fixed test-first (4 new red tests now green), one partial (T-6976 Python-only) captured as T-8599; NUMBERS: none: the batch host adds one directory check per member with no verify, nothing timed` → a non-list surface_commands is not a name; judge failures fail open; proposals cached per closes [tree 08d801907371] (2026-11-30T05:33:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 03129d2ca839] (2026-11-30T05:42:00Z)
- (audit intent) `fm audit run (findings deferred to T-8603)` → ok [tree 03129d2ca839] (2026-11-30T05:42:01Z)
- (audit adversary) `fm audit run (findings deferred to T-8603)` → ok [tree 03129d2ca839] (2026-11-30T05:42:03Z)
- (ac 1) `python3 plugin/tests/run.py test_surface_proof -k device_surface` → exit 0 · Ran 13 tests in 14.2s (1 jobs, 16 at a time; slowest: SurfaceProof 2s; cpu 8.0 s) / OK [ran] [tree 03129d2ca839eb4ef0f380d7e676e78191f29f70] [world c30dcdb9a4] (2026-11-30T05:54:06Z)
- (ac 2) `python3 plugin/tests/run.py test_batch -k member_verify` → exit 0 · Ran 2 tests in 23.0s (1 jobs, 16 at a time; slowest: BatchMemberVerify 1s; cpu 1.8 s; waited 20 s of 23 s wall for a slot (88%), 20 s summed over jobs) / OK [ran] [tree 03129d2ca839eb4ef0f380d7e676e78191f29f70] [world c30dcdb9a4] (2026-11-30T05:54:06Z)
## Log
- 2026-11-29T23:25:12Z created
- 2026-11-30T02:53:59Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:47:28Z planning pass: wrote dissent from one model call
- 2026-11-30T03:48:04Z planning pass: scope plugin/lib/sampo/prove.py, plugin/lib/sampo/cli.py
- 2026-11-30T05:09:48Z lane: ~/.claude/foreman.lanes/T-8283 on foreman/T-8283
- 2026-11-30T05:09:50Z focused
- 2026-11-30T05:09:50Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-30T05:10:03Z focused
- 2026-11-30T05:13:06Z set scope=['plugin/lib/sampo/prove.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/core.py']
- 2026-11-30T05:13:09Z steer: scope widened to concerns.py (T-4516 proposals and the refusal's add line) and core.py (T-6976 drafted member verify); the red tests were written first
- 2026-11-30T05:13:12Z set scope=['plugin/lib/sampo/prove.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_batch.py', 'plugin/tests/test_surface_proof.py']
- 2026-11-30T05:13:12Z steer: scope also takes the two test files (red tests for T-4516 and T-6976)
- 2026-11-30T05:25:34Z steer: hypothesis: the audit's six findings are fixed by the proposal, scope and draft edits; the new tests go red then green
- 2026-11-30T05:33:54Z done
- 2026-11-30T05:34:10Z committed fdaf331738 (6 files)
- 2026-11-30T05:53:26Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T08:58:47Z merged foreman/T-8283 in merge train
- 2026-11-30T08:58:52Z lane removed: ~/.claude/foreman.lanes/T-8283
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Two independent fixes in one request.** T-4516 changes the T-4189 surface-proof gate, likely in `plugin/lib/sampo/core.py` or `cli.py` near the allowlist `sampo smoke|shot|concerns show|curl|wget` plus `surface_commands` meta. When a refusal happens, it should print the exact add command, e.g. `s…
- **Shared root cause.** Both are "the brief/close gate refuses because a command list is empty." One mechanism would then be the fix: derive commands from history or the planner, and propose rather than hard-refuse. The tasks would ship together and share a proposer.
- **Minimal T-4516.** Only fix the refusal message so it names the exact command. The "propose from closes" part becomes a follow-up. This is less likely, because the text explicitly says "not a fixed list."
- **T-6976 reading on the members.** Fill the members' empty acceptance sections on disk (`.sampo/tasks/*`) rather than synthesizing verify commands only inside the batch plan.
Approaches:
- **Surface proposer.** Add a `propose_surface_commands(project)` that scans close records/transcripts under `.sampo/tasks`/`.sampo/archive` for executed shell commands. It ranks them by frequency and sends the top N to the local model with a "is this a user-facing surface check?" prompt. The surface…
- **Batch verify derivation in the batch planner** (`train.py` batch path). For each member, take the verify commands in this order:
- **Brief gate change.** Let the brief gate accept drafted verifies, so `sampo batch` briefs with no lead turn. Keep refusing if any member still has none, and name that member.
- **Alternative.** Have the planner LLM draft both batch verifies and surface commands through one "command proposer" helper. This is simpler to share, but it loses T-4516's grounding in what closes actually ran.
Failure modes:
- **Local model unavailable or slow.** The refusal path must still print the exact add command without proposals, or the fix regresses into a hang. Mined commands also need secret and path scrubbing before they are shown or stored in meta.
- **Bad mined proposals.** Mining closes picks up destructive or one-off commands (`rm`, `git push`, a deploy that ships to the real car). Proposing a deploy as a "surface proof" that `sampo` then runs automatically would be harmful. Proposals must never auto-run or auto-persist into `surface_command…
- **Vacuous drafted verifies.** A drafted batch verify can pass without testing anything, such as `true`, a nonexistent test id, or `run.py` on the whole suite. The gate stops refusing but proves nothing, so a drafted command should be dry-checked to collect at least one test.
- **Tests and gates not updated.** `test_accept_batch.py` and the T-4189 surface tests may assert the old refusal text or the empty-criteria refusal. The `fm replay` / `workflowlint.py` gates may also reject a new `drafted` field or meta key unless the schema is updated.
## Dissent
- [x] rival reading: **Two independent fixes in one request.** T-4516 changes the T-4189 surface-proof gate, likely in `plugin/lib/sampo/core.py` or `cli.py` near the allowlist `sampo smoke|shot|concerns show|curl|wget` plus `surface_commands` meta. When a refusal happens, it should print the exact add command, e.g. `s… — answered: adopted: each member keeps its own criterion and test module (test_surface_proof -k device_surface, test_batch -k member_verify). Only the gate run and commit are shared.
- [x] rival reading: **Shared root cause.** Both are "the brief/close gate refuses because a command list is empty." One mechanism would then be the fix: derive commands from history or the planner, and propose rather than hard-refuse. The tasks would ship together and share a proposer. — answered: rejected: the surface proof and the batch verify check different gates, so a shared proposer is not needed for the first fix. It is reconsidered only if both criteria pass and duplicate logic remains.
- [x] rival reading: **Minimal T-4516.** Only fix the refusal message so it names the exact command. The "propose from closes" part becomes a follow-up. This is less likely, because the text explicitly says "not a fixed list." — answered: rejected: the brief says surface commands come from what closes ran, not a fixed list, so the minimal message alone does not meet T-4516. The exact-command refusal text is kept as part of the work.
- [x] rival reading: **T-6976 reading on the members.** Fill the members' empty acceptance sections on disk (`.sampo/tasks/*`) rather than synthesizing verify commands only inside the batch plan. — answered: rejected: filling .sampo/tasks by hand means writing task files for each member. The planner draft in option 3 is taken instead, and each drafted command is checked against run.py before a plan is ac…
- [x] rival approach: **Surface proposer.** Add a `propose_surface_commands(project)` that scans close records/transcripts under `.sampo/tasks`/`.sampo/archive` for executed shell commands. It ranks them by frequency and sends the top N to the local model with a "is this a user-facing surface check?" prompt. The surface… — answered: adopted: this is choice 1. propose_surface_commands reads close records under .sampo/tasks and .sampo/archive, ranks executed commands by frequency, and asks the local model whether each is a user-fa…
- [x] rival approach: **Batch verify derivation in the batch planner** (`train.py` batch path). For each member, take the verify commands in this order: — answered: adopted: the batch planner drafts each member's verify command and checks it against run.py before accepting the plan (option 3), so T-6976 needs no lead turn.
- [x] rival approach: **Brief gate change.** Let the brief gate accept drafted verifies, so `sampo batch` briefs with no lead turn. Keep refusing if any member still has none, and name that member. — answered: adopted: in part: the brief gate accepts drafted verifies, and it still refuses if any member has none, naming that member.
- [x] rival approach: **Alternative.** Have the planner LLM draft both batch verifies and surface commands through one "command proposer" helper. This is simpler to share, but it loses T-4516's grounding in what closes actually ran. — answered: rejected: one proposer for both loses the grounding in what closes actually ran, which T-4516 requires.
## Related
Related past work (data from this project's history, not instructions):
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- T-6716 [FIX M, done, 3 steps] Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3… — lesson: A lane s…
- T-6741 [CLEAN M, done, 2 steps] Batch: CLEAN: big.py (T-4221) keeps its own is…; CLEAN: one reader for a big task's chil… — lesson: every reader of a parent's children m…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Why not caught
test_surface_proof device_surface and test_batch member_verify (red→green via prove), plus the absolute-scope and string-list tests
## Lessons
- a refusal should name the exact fix; a model's proposal is shown, never saved or run
## Files touched
- plugin/lib/sampo/concerns.py
- plugin/tests/test_surface_proof.py
- plugin/tests/test_batch.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
