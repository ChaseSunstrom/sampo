---
id: T-3008
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-04T19:26:32Z
updated: 2026-12-04T00:58:18Z
inferred_deps: [T-2971]
inferred_why: T-2971: named in its request
builder: 2026-12-04T00:58:18Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Train the reasoning style into a small model: the 27B solves exam scenarios with the…
## Raw request
> Train the reasoning style into a small model: the 27B solves exam scenarios with the --reason state format, only test-passing runs are kept with the shortest correct trace per scenario preferred (concise-reasoning training against overthinking), and a 4B is LoRA-tuned on them through T-2971's pipeline; judged on held-out scenarios against its base with native thinking on and off by fix rate and tokens per fix (T-3005)
## Interpretation
Reading 1 (chosen): build the parts of the concise-reasoning distillation that the code can prove here: the trace export learns to keep only runs of the --reason state arm and, per scenario, only the shortest green one (fewest tokens, ties fewer messages), with the reason arm, tokens and thinking mode in its provenance; and a held-out comparison of base against tuned, each with native thinking on and off, by fix_rate and tokens_per_fix. The GPU training and the 27B farm run are T-2971's --sft runner and live runtime, which this task uses when it lands and never reimplements. Reading 2 (ruled out): train the 4B inside this task, including its own LoRA runner and the farm, because T-2971 owns the --sft runner and its toolchain probe, the GPU is shared and a test cannot prove a trained weight, so two tasks would build one trainer.
## Assumptions (confidence)
## Acceptance criteria
- [ ] traces.export keeps, with reason=state and shortest=True, only runs whose answers dir says reason state and, per scenario, the single green run with the fewest tokens (ties: fewer messages), and its provenance holds reason, tokens and thinking — verify with `grep -q 'def shortest' ~/.claude/foreman/plugin/lib/sampo/traces.py && python3 ~/.claude/foreman/plugin/tests/run.py test_traces`
- [ ] sampo exam models --traces DIR takes --reason ARM and --shortest and passes them to the export; the Claude-slot refusal, dedupe and sensitive-project refusal still hold — verify with `python3 ~/.claude/foreman/plugin/tests/run.py test_traces && grep -q -- '--shortest' ~/.claude/foreman/plugin/lib/sampo/cli.py`
- [ ] a base-against-tuned comparison over the same held-out scenario ids gives each arm (native thinking on and off) fix_rate and tokens_per_fix, refuses arms whose scenario ids differ, and is printed by sampo exam models --compare — verify with `grep -q 'def compare_arms' ~/.claude/foreman/plugin/lib/sampo/traces.py && python3 ~/.claude/foreman/plugin/tests/run.py test_traces`
## Non-goals
## Approach (options → choice → why)
Option 1: extend plugin/lib/sampo/traces.py export with reason and shortest selectors read from each run's answers files (reason, thinking, events tokens), wire `sampo exam models --traces DIR --reason state --shortest`, and add a compare of base and tuned arms over the same held-out ids reusing louhi._per_fix. Likely outcome: the training set is verified, state-format and shortest per scenario, and the comparison is ready for the day an adapter exists. Option 2: use-what-exists: only run the existing --traces export and score arms by hand with `exam models show`. Likely outcome: includes every green trace, long ones too, so the model learns the overthinking the task is meant to remove. Fails if: a scenario has several green runs and the long one is kept. Option 3: do-less: add only the shortest selector and leave the arm comparison to the show line. Likely outcome: half the request, no thinking on/off comparison. Fails if: the tuned arm is not scored with native thinking both ways, so the tokens-per-fix claim cannot be checked. Option 4: build the whole pipeline including a LoRA runner here. Likely outcome: a duplicate of T-2971 step 4 and an untestable GPU path. Fails if: T-2971 lands its --sft first and the two runners collide. Choice 1 (75%): small, testable with fakes, uses what T-2995 and T-3006 built, and leaves training to T-2971.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in plugin/tests/test_traces.py: the reason-state and shortest selection (two green runs of one scenario keep the shorter; a native-arm run is skipped), provenance fields, and compare_arms on matching and mismatched id sets  <- CURRENT
2. [ ] traces.export: reason and shortest selectors read from each run's answers files (reason, thinking, events tokens); keep meta untouched
3. [ ] traces.compare_arms reusing louhi._per_fix, and the --reason, --shortest and --compare flags on exam models in cli.py and louhi.py
4. [ ] run test_traces and the gates affected; docs line in the exam models help text noting that training itself is T-2971's --sft and that the tuned arm joins the compare when it exists
5. [ ] when T-2971's --sft has landed, farm, train and record numbers in research; if it has not, log that and capture nothing new (the pipeline task owns it)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `grep -q 'def shortest' ~/.claude/foreman/plugin/lib/sampo/traces.py && python3 ~/.claude/foreman/plugin/tests/run.py test_traces` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:12:14Z)
- (ac 2) `python3 ~/.claude/foreman/plugin/tests/run.py test_traces && grep -q -- '--shortest' ~/.claude/foreman/plugin/lib/sampo/cli.py` → ✗ exit 1 · Ran 11 tests in 14.1s (2 jobs, 16 at a time; slowest: Traces 1s, TracesExport 0s; cpu 11.4 s) / OK [ran] [world c30dcdb9a4] (2026-12-03T19:12:14Z)
- (ac 3) `grep -q 'def compare_arms' ~/.claude/foreman/plugin/lib/sampo/traces.py && python3 ~/.claude/foreman/plugin/tests/run.py test_traces` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-03T19:12:14Z)
- (ac 1) `grep -q 'def shortest' ~/.claude/foreman/plugin/lib/sampo/traces.py && python3 ~/.claude/foreman/plugin/tests/run.py test_traces` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:57:59Z)
- (ac 2) `python3 ~/.claude/foreman/plugin/tests/run.py test_traces && grep -q -- '--shortest' ~/.claude/foreman/plugin/lib/sampo/cli.py` → ✗ exit 1 · Ran 11 tests in 17.7s (2 jobs, 16 at a time; slowest: Traces 2s, TracesExport 1s; cpu 12.1 s) / OK [ran] [world c30dcdb9a4] (2026-12-04T00:57:59Z)
- (ac 3) `grep -q 'def compare_arms' ~/.claude/foreman/plugin/lib/sampo/traces.py && python3 ~/.claude/foreman/plugin/tests/run.py test_traces` → ✗ exit 1 · (no output) [ran] [world c30dcdb9a4] (2026-12-04T00:57:59Z)
## Log
- 2026-11-04T19:26:32Z created
- 2026-12-04T00:58:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3008.builder.md
## Follow-ups captured
