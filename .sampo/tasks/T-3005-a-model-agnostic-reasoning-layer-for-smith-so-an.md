---
id: T-3005
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-3006, T-3007, T-3008]
source: user
created: 2026-11-04T19:24:49Z
updated: 2026-12-04T01:01:16Z
builder: 2026-12-04T01:01:16Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# A model-agnostic reasoning layer for Smith, so any model reasons better without…
## Raw request
> A model-agnostic reasoning layer for Smith, so any model reasons better without overthinking: a compact structured thought state carried between turns (goal, facts, hypothesis, next check, confidence) instead of prose thinking; native thinking off and an adaptive budget per step (none, brief, deliberate when confidence is low or a check failed); hypotheses turned into checks before commits; a cheap vote only on low-confidence steps; measured on Louhi held-out against native thinking on and off by fix rate and tokens per fix, adopted per model only where it beats both. User: 'a generic like neuralese like structure that allows reasoning on any model, but genuinely better and really really good, almost like yours, and not over doing it like qwen, and can work on any model'
## Interpretation
Reading 1 (chosen): T-3005 is an umbrella whose first part (T-3006: --reason state, thinking off with deliberate turns on low confidence, a failed check or a loop break, a named check before an edit) is done and whose training and probe parts are their own tasks (T-3007 probe, T-3008 trained small model, T-4109 steward). What is left in its own request is two things: (a) a cheap vote on low-confidence steps only, and (b) adoption per model only where the state arm beats both native thinking and off, judged by fix rate and tokens per fix; today the exam keeps a model's arm from just off vs native (louhi.THINK_ARMS, think_pair, smith.think_arm), so the reasoning layer itself can never be adopted. Reading 2 (ruled out): rebuild the reasoning layer or fold in the probe and the LoRA training here, because T-3007 needs weights and a GPU this machine lacks and T-3008 and T-4109 are separate tasks already; this task stays one subsystem (smith.py plus louhi.py arm adoption), so no big-plan split.
## Assumptions (confidence)
## Acceptance criteria
- [ ] with --reason state and --vote 3, a turn whose state confidence is under LOW_CONFIDENCE draws two more cheap thinking-off samples, runs the majority action, and journals one vote record; a confident turn, a failed-check turn and a run without --vote draw none (fake model) — verify with `python3 plugin/tests/run.py test_reason_vote`
- [ ] the exam keeps a model's thinking arm from three arms: state is kept only when it fixed strictly more than both off and native, or fixed as many with fewer tokens per fix than both; a tie with off keeps off; a kept state arm makes a local profile run with --reason state by default and think_ran reports it — verify with `python3 plugin/tests/run.py test_exam_think_state`
- [ ] the existing reason and exam thinking tests still pass — verify with `python3 plugin/tests/run.py test_code_reason test_exam_think`
## Non-goals
## Approach (options → choice → why)
Option 1: add --vote N to smith (under --reason state, on a low-confidence turn only, N-1 more cheap thinking-off samples of the action, majority by a normalized action key, journaled as kind vote) and extend the exam arm pick to three arms (off, native, state) with a tokens-per-fix tie-break; likely outcome: both missing pieces land with fake-model tests and the live measurement runs later where models exist. Option 2: use-what-exists: reuse the loop-break and budget machinery as the vote (re-ask on low confidence via the existing deliberate turn); likely outcome: no independent samples, so it is not a vote and adds nothing the deliberate turn lacks. Option 3: do-less: only add state to THINK_ARMS and skip the vote; fails if the request's cheap vote on low-confidence steps is part of what done means (it is named in the capture). Option 4: vote on every step; fails if tokens per fix rise, which is the overthinking the user wants gone, and the capture says only on low-confidence steps. Choice 1 (75%): smallest change that covers every named piece, with the vote off by default so no run changes until the exam adopts it.
## Risks and rollback
Vote is off by default (--vote 0), so no run changes until adopted; a wrong vote picks the first sample, same as today. State adoption changes a local profile default only when the exam keeps it; undo by deleting the kept-arm record (default returns to off). Old kept-arm records stay valid.
## Execution prompt
## Steps
1. [ ] Write failing tests first: plugin/tests/test_reason_vote.py (fake-model vote on a low-confidence turn, none on confident, failed-check or no --vote) and plugin/tests/test_exam_think_state.py (three-arm pick, tie keeps off, tokens-per-fix tie-break, kept state sets the local default arm); run both red  <- CURRENT
2. [ ] In plugin/lib/sampo/smith.py add --vote N (default 0, only with --reason state): on a low-confidence turn draw N-1 extra thinking-off samples, take the majority by a normalized action key (tool and target), fall back to the first on no majority, journal kind vote with the counts; validate the flag in the CLI like --reason
3. [ ] In plugin/lib/sampo/louhi.py extend THINK_ARMS, arm_of and think_pair to off, native and state with the tokens-per-fix tie-break, and in smith.think_arm and think_ran let a kept state arm be a local profile's default reason; keep old kept-arm records valid
4. [ ] Run the three criteria green, then sampo check --affected; record in research that the live held-out measurement of the state arm against native and off waits on a model-capable host (it uses the existing sampo exam run --reason state arms)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_reason_vote` → ✗ exit 1 · run.py: no test matches test_reason_vote [ran] [world c30dcdb9a4] (2026-12-03T19:16:05Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_think_state` → ✗ exit 1 · run.py: no test matches test_exam_think_state [ran] [world c30dcdb9a4] (2026-12-03T19:16:05Z)
- (ac 3) `python3 plugin/tests/run.py test_code_reason test_exam_think` → ✗ exit 124 · not run class: test_code_reason.State.test_a_state_is_read_leniently_and_capped / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T19:16:05Z)
- (ac 1) `python3 plugin/tests/run.py test_reason_vote` → ✗ exit 1 · run.py: no test matches test_reason_vote [ran] [world c30dcdb9a4] (2026-12-04T01:01:00Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_think_state` → ✗ exit 1 · run.py: no test matches test_exam_think_state [ran] [world c30dcdb9a4] (2026-12-04T01:01:00Z)
## Log
- 2026-11-04T19:24:49Z created
- 2026-11-04T19:25:24Z set depends_on=['T-3006']
- 2026-11-04T19:26:32Z set depends_on=['T-3006', 'T-3007', 'T-3008']
- 2026-11-05T04:44:09Z blocked: umbrella: part 1 T-3006 done; parts T-3010 (verifier search) and T-3007 (hidden-state probe) planned
- 2026-11-10T14:30:29Z steer (user 2026-11-10): the Sampo steward model (T-4109) is to be this reasoning layer for smaller models, text thought state for any model and a learned latent prefix for open-weight ones
- 2026-11-30T17:55:01Z unblocked: T-3518: blocked 7+ days; its parts T-3010 and T-3007 are planned
- 2026-12-03T19:11:54Z set tier=M
- 2026-12-03T19:11:55Z retiered L to M: the plan is two source files (smith.py, louhi.py) and two tests; the umbrella's other parts are T-3007, T-3008, T-4109
- 2026-12-04T01:01:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3005.builder.md
## Follow-ups captured
