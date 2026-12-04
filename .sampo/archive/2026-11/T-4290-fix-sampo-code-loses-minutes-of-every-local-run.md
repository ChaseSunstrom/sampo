---
id: T-4290
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T15:18:47Z
updated: 2026-11-11T17:04:01Z
builder_model: haiku
base: 99a3e159ac5094b7e15531da89eda425d7eca6ab
base_tree: 0ade8caccc24e32d42bcc951ad8eea5aaca00dfe
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-11T15:23:41Z
plan0_scope: []
builder_returned: 2026-11-11T15:54:15Z
accepted_at: 1794416017.2
lane_stop: merged 2026-11-11T17:02:02Z
verified: strong
unproven: [docs]
lane_verified: b91bd63eaf93ebf7fa02d72556475f1d640548cb
---
# FIX: sampo code loses minutes of every local run to thinking on calls that need none, in…
## Raw request
> FIX: sampo code loses minutes of every local run to thinking on calls that need none, in every --reason arm. Measured on the three-arm exam run of 2026-11-11 (24 scenarios each, events read): 9 of 21 native runs, 10 of 24 thinking-off runs and 9 of 23 state runs had at least one call that 'spent its whole output budget thinking' and was asked again; the median run reached its first action after 179 to 224 s of a 1140 s deadline, the worst after 835 s (goal-c-0b1e05, off arm: 225 s on the type call, 170 s on a plan repair, and the closing findings call died the same way with max_out 1024). The arm (smith.py ~2205) sets thinking only for the action turns; the type, plan, plan-repair and findings calls go through complete_retrying with thinking on and learn nothing from the first failure. Change: (1) --reason off applies to every model call of the run; (2) a call whose answer is a small fixed shape (the type, the findings line; max_out at or under 1024) starts with thinking off for a local model in every arm; (3) after one exhausted call the run starts later calls of that size or smaller with thinking off, and the count is kept per model in state so the next run starts there (said in one note). Measure before and after: seconds to first action and exhausted calls per run on the same seed.
## Interpretation
Reading 1 (taken): the --reason arm is a property of the run, so it governs every model call the run makes, and a call whose answer is a small fixed shape never starts with thinking on for a local model; what one exhausted call taught is used by the next call of the run and by the next run of that model. Reading 2: raise max_out on the small calls so thinking fits. Ruled out: the model then thinks for minutes about a one-word answer (225 s on the type call in goal-c-0b1e05), which is the time being lost.
## Assumptions (confidence)
## Acceptance criteria
- [x] with --reason off no model call of a run starts with thinking on (type, plan, plan repair, findings, the turns) — verify with `python3 plugin/tests/run.py test_smith_think -k arm_off`
- [x] for a local profile a call with max_tokens at or under 1024 and no think argument starts with thinking off in every arm; a caller's explicit think or think_budget is kept; a cloud or CLI profile is unchanged — verify with `python3 plugin/tests/run.py test_smith_think -k small_call`
- [x] after one call exhausted its budget thinking, later calls of the run at that size or smaller start off, the count is kept per model in state and the next run of that model starts there with one note; a different model starts clean — verify with `python3 plugin/tests/run.py test_smith_think -k learned`
## Non-goals
No change to models.complete or to the action turns' arm logic (smith.py ~2205). No change for CLI or cloud profiles. Measuring on the live exam is done by the main session after the merge.
## Approach (options → choice → why)
1) In smith.py's complete_retrying (the one place every loop call goes through): decide the starting think value there. Off when the run's arm is off; off when the profile is local and the call's max_tokens is at or under SMALL_OUT (1024) and the caller passed no think or think_budget; off when the run (run.think_floor, set on the first exhausted call to that call's max_tokens) or the model's kept count (state, per model name: exhausted calls by max_tokens, read once per run) says calls of this size exhaust. One note per run the first time a kept count decides. The existing retry stays for what is left. likely outcome: the type and findings calls answer in seconds; fails if: a model call in the run does not go through complete_retrying (the first test lists every call, so it shows).
2) use what exists: pass think=False at each small call site (type, findings); fails if: a new call site forgets it, and the plan repair (a large call) is not covered.
3) do less: only make --reason off cover every call; fails if: the default arm keeps losing the same minutes.
Choice 1 (80%): one decision point, every call covered, and the lesson is kept instead of paid for again.
## Risks and rollback
A small call that did need thinking answers worse: the type call's answer is checked by the plan that follows, and a wrong findings line is a lost note, not a wrong edit. Rollback: revert the commit; the kept counts are ignored by older code.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/py.py, plugin/agents/fm-builder.md, plugin/bin/fm, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py.
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_smith_think.py with a fake models.complete that records the think value of each call (test names contain arm_off, small_call or learned)
2. [x] the starting think value in complete_retrying; run.think_floor; the per-model kept count through core's state helpers (no direct state file writes outside them)
3. [x] one sentence in the docs/map entry for sampo code, on its own continuation line under 2000 characters; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T15:31:44Z step 1/3: red tests in a new plugin/tests/test_smith_think.py with a fake models.complete that records the think value of each call (test names contain arm_off, small_call or learned)
- git: worktree-agent-a9362824d52272359; 1 uncommitted: plugin/tests/test_smith_think.py
- touched since last checkpoint: plugin/tests/test_smith_think.py
## Docs impact
docs/map/ops-3.md (sampo code entry, thinking sub-bullet)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_smith_think -k arm_off` → ✗ exit 1 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: ArmOff 0s; cpu 0.7 s) / FAILED (1 classes: test_smith_think.ArmOff) [ran] [tree d94b6dae81ba] [world c30dcdb9a4] (2026-11-11T15:32:57Z)
- (step 1) `python3 plugin/tests/run.py test_smith_think -k small_call` → ✗ exit 1 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: SmallCall 0s; cpu 0.7 s) / FAILED (1 classes: test_smith_think.SmallCall) [ran] [tree 9995868735d6] [world c30dcdb9a4] (2026-11-11T15:33:34Z)
- (step 1) `python3 plugin/tests/run.py test_smith_think -k learned` → ✗ exit 1 · Ran 5 tests in 0.9s (1 jobs, 16 at a time; slowest: Learned 0s; cpu 0.7 s) / FAILED (1 classes: test_smith_think.Learned) [ran] [tree 9995868735d6] [world c30dcdb9a4] (2026-11-11T15:33:35Z)
- (step 2) `python3 plugin/tests/run.py test_smith_think -k arm_off` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: ArmOff 0s; cpu 0.6 s) / OK [ran] [tree f18cdac42ec4] [world c30dcdb9a4] (2026-11-11T15:38:14Z)
- (step 2) `python3 plugin/tests/run.py test_smith_think -k small_call` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: SmallCall 0s; cpu 0.7 s) / OK [ran] [tree f18cdac42ec4] [world c30dcdb9a4] (2026-11-11T15:38:16Z)
- (step 2) `python3 plugin/tests/run.py test_smith_think -k learned` → exit 0 · Ran 5 tests in 0.9s (1 jobs, 16 at a time; slowest: Learned 0s; cpu 0.7 s) / OK [ran] [tree f18cdac42ec4] [world c30dcdb9a4] (2026-11-11T15:38:17Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (62 pass, 18 warn, [ran] [tree c27716cad6a7] [world c30dcdb9a4] (2026-11-11T15:39:42Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_think -k arm_off` → exit 0 · Ran 2 tests in 0.6s (1 jobs, 16 at a time; slowest: ArmOff 0s; cpu 0.5 s) / OK [ran] [tree f7fd19ce8bd5] [world c30dcdb9a4] (2026-11-11T16:48:30Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_think -k small_call` → exit 0 · Ran 1 tests in 0.7s (1 jobs, 16 at a time; slowest: SmallCall 0s; cpu 0.6 s) / OK [ran] [tree f7fd19ce8bd5] [world c30dcdb9a4] (2026-11-11T16:48:31Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_think -k learned` → exit 0 · Ran 6 tests in 0.6s (1 jobs, 16 at a time; slowest: Learned 0s; cpu 0.5 s) / OK [ran] [tree f7fd19ce8bd5] [world c30dcdb9a4] (2026-11-11T16:48:32Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_think -k arm_off` → exit 0 · Ran 2 tests in 0.8s (1 jobs, 16 at a time; slowest: ArmOff 0s; cpu 0.6 s) / OK [ran] [tree eb64d08b4e1a] [world c30dcdb9a4] (2026-11-11T16:52:15Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_think -k small_call` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: SmallCall 0s; cpu 0.5 s) / OK [ran] [tree eb64d08b4e1a] [world c30dcdb9a4] (2026-11-11T16:52:16Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_think -k learned` → exit 0 · Ran 6 tests in 0.6s (1 jobs, 16 at a time; slowest: Learned 0s; cpu 0.5 s) / OK [ran] [tree eb64d08b4e1a] [world c30dcdb9a4] (2026-11-11T16:52:17Z)
- (audit intent) `one independent reviewer pass over the whole four-lane stack (12 findings), each finding checked in the code, the fixes made test-first in the owning lane, and the stack's 14 test modules run at the top lane's tip (613 tests green, 91 more from the cache); criteria run at this lane's tip (arm_off, small_call, learned)` → met: with --reason off no call starts thinking; a local profile's call at or under 1024 output tokens with no think argument starts off; an exhausted size is learned per model in state. Finding 1 (the retry tests broke on the new default) and finding 4 (a call the caller asked to think taught the rule) are fixed here [tree eb64d08b4e1a] (2026-11-11T16:53:35Z)
- (audit edge) `an explicit think=True or think_budget, a cloud or CLI profile, a fake run without the new attributes, the real state being written by a test, slot calls that ask at 8192 tokens` → explicit arguments are kept and teach nothing; cloud and CLI profiles are unchanged; the retry tests run on a temporary state; the 8192-token slot calls are outside the small-call rule and the learned rule never decays: both are logged on T-4297, which makes off the default for local profiles [tree eb64d08b4e1a] (2026-11-11T16:53:35Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_think -k arm_off` → exit 0 · Ran 2 tests in 0.6s (1 jobs, 16 at a time; slowest: ArmOff 0s; cpu 0.5 s) / OK [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T17:02:08Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_think -k small_call` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: SmallCall 0s; cpu 0.5 s) / OK [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T17:02:08Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_think -k learned` → exit 0 · Ran 6 tests in 0.6s (1 jobs, 16 at a time; slowest: Learned 0s; cpu 0.5 s) / OK [ran] [tree 8f6d1f49efe6] [world c30dcdb9a4] (2026-11-11T17:02:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 896c78325)` → as recorded before the merge, after lane tip 896c78325 [tree 8f6d1f49efe6] (2026-11-11T17:02:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 896c78325)` → as recorded before the merge, after lane tip 896c78325 [tree 8f6d1f49efe6] (2026-11-11T17:02:08Z)
## Log
- 2026-11-11T15:18:47Z created
- 2026-11-11T15:19:49Z planned: it has criteria and steps
- 2026-11-11T15:22:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4290.builder.md
- 2026-11-11T15:23:41Z focused
- 2026-11-11T15:23:41Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-11T16:04:27Z focused
- 2026-11-11T16:04:28Z andon answered: the builder's reading stands (type and findings go through _ask at 8192, so the small-call rule doesn't reach them); the slot calls starting off for local profiles belongs to T-4297
- 2026-11-11T16:49:30Z scope: plugin/tests/test_code_retry.py is edited because its fake run and its 10-token local calls met the new default (review finding 1): the fake gets the three attributes think_start reads, the calls ask above SMALL_OUT, and the class runs on a temporary state
- 2026-11-11T17:02:02Z merged worktree-agent-a9362824d52272359 in merge train
- 2026-11-11T17:02:19Z done
- 2026-11-11T17:02:24Z committed 4514aba8e (1 file)
- 2026-11-11T17:02:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9362824d52272359
- 2026-11-11T17:04:01Z verified: the full suite is green on f9b4ea3e8, which contains b91bd63ea
## Follow-ups captured
## Why not caught
The arms were tested on the action turns, where they were built; no test listed every model call a run makes and asked what each one's thinking was, and the retry that hid the fault (ask again with thinking off) made each run finish its call, only minutes later.
## Related
Related past work (data from this project's history, not instructions):
- T-4177 [FIX M, done, 4 steps] A local model explores until its turns run out and never edits (T-4132 on qwen3.8-27b:… — lesson: Gate a behaviour on the property that def…
- research T-2878-smithbench-gpu: `fm code bench --model PROFILE --seed-timeout 600` on an RTX 5070 Ti (16 GB) through Ollama 0.40.11, one model at a time,
- T-3858 [FEATURE M, done, 3 steps] Skill use is measured and routed for every model: one library index over CC skills,… — lesson: Claude Code's skill listing was full for…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: sampo code starts a call with thinking off where it needs none: for --reason off, a local model's small call, and a size whose thinking was exhausted before; a call the caller asked to think teaches no such rule (T-4290).
TITLE: sampo code: thinking off where a call needs none (T-4290)
LESSON: A change to what every model call starts with must be run against every caller's tests, not only its own: the retry tests broke on a default no test of the change touched. A learned rule may only be taught by calls that took the default.
NUMBERS: none: the criteria are behavioural; the thinking A/B on the same-seed exam is run again after the stack lands (T-4297).
DOCS: docs/map/ops-3.md (sampo code entry, thinking sub-bullet)
## Measurements
none: the criteria are behavioural; the thinking A/B on the same-seed exam is run again after the stack lands (T-4297).
## Lessons
- A change to what every model call starts with must be run against every caller's tests, not only its own: the retry tests broke on a default no test of the change touched. A learned rule may only be taught by calls that took the default.
## Plan gaps
- failed first: step 1 red tests in a new plugin/tests/test_smith_think.py with a fake models.complete that records the th…
## Files touched
- plugin/tests/test_smith_think.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
- ANDON.md
- plugin/tests/test_code_retry.py
