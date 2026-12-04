---
id: T-3123
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/selfaware.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: user
created: 2026-11-05T03:15:19Z
updated: 2026-12-03T12:47:13Z
review_freed: 2026-11-22T14:49:51Z
planned_by: run-plan
rival_at: 2026-11-29T14:22:58Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_self_aware.py -q, python3 -m pytest plugin/tests/test_selfcheck.py -q, python3 -m pytest plugin/tests/test_misses_catches.py -q]
batched_in: T-8268
---
# Self-awareness: Sampo notices what the user would otherwise point out: a miss ledger from the user's pointing-out messages, turn-end self-checks per miss class, and a next-ask review at each task boundary
## Raw request
> Self-awareness: Sampo notices what the user would otherwise point out: a miss ledger from the user's pointing-out messages, turn-end self-checks per miss class, and a next-ask review at each task boundary
## Interpretation
The user (2026-11-05): 'think about how to make yourself more self aware and capture things like that in the future so I don't need to point them out, and fo everything thing', after one evening of pointing out a stalled page, unfiled Sampo bugs, an unmeasured merge queue, local models never used on real work and 5,000 cards with no view. Reading 1 (chosen): every user message that points something out is a miss, logged with its class; each class gets a cheap turn-end check that fires before the user would (stalled user asks, unfiled workarounds, long waits with no measured cause, outputs at scale with no view, goals unreachable at the current rate, capabilities unused on real work, dead or silent background jobs); at each task boundary the next-request predictor's top guesses that nothing covers become captures; the measure is user-pointed misses per day, trending down. Reading 2: a reminder in the rules only; rejected, a rule without a check is what failed tonight.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a user message that points something out (why is X not done, are you also, have you tried, how come, can we improve) is logged as a miss with its class and the turn it came; sampo misses shows them by class and per day — verify with `python3 plugin/tests/run.py test_self_aware`
- [ ] the turn-end checks fire for each class with numbers: a user-sourced task unmoved for an hour, a refusal routed around with no capture that turn, a merge or slot waiting over 30 min, a store over 500 items with no page listing it, a target unreachable at the measured rate, a capability with zero real-work uses, a background job silent for 30 min — verify with `python3 plugin/tests/run.py test_self_aware`
- [ ] at each task boundary the predictor's top three next asks that no open task covers are captured with source 'predicted'; a predicted capture the user later asks for counts as a catch — verify with `python3 plugin/tests/run.py test_self_aware`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: the Stop hook's reply gates, the friction digest, the ledger's events, the next-request predictor and the blind-spots lens; add a miss ledger and one check per class; likely outcome: the drive surfaces each class's hit with its numbers before the user asks. 2. Do less: a weekly report of misses; fails if: tonight's misses each cost hours before the user noticed. 3. A model reads every turn for misses; fails if: models advise and proof decides, and most classes are measurable without a model. Choice 1 (75%)
## Risks and rollback
Miss classification may mislabel a neutral question as a miss, and turn-end checks add a small latency to each reply; predicted captures could fill the store with guesses the user never wants. To undo, disable the miss ledger and the per-class checks behind their flag, and delete the rows with source 'predicted' so the captures list returns to user-sourced items only.
## Execution prompt
## Steps
1. [ ] part 1: the miss ledger and classes (test-first)  <- CURRENT
2. [ ] part 2: the turn-end checks per class
3. [ ] part 3: the boundary review from the predictor
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-05T03:15:19Z created
- 2026-11-05T03:15:24Z set approved=True
- 2026-11-05T03:20:51Z blocked: umbrella: parts T-3126 to T-3128 wait for builder slots
- 2026-11-22T14:50:10Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 100%)
- 2026-11-29T14:21:39Z planning pass: wrote risks from one model call
- 2026-11-29T14:53:22Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:24:35Z planning pass: wrote dissent from one model call
- 2026-11-29T15:24:42Z planning pass: scope plugin/lib/sampo/selfaware.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/miss.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/hooks.py
- 2026-11-29T23:24:55Z batched into T-8268
- 2026-12-03T12:47:13Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [ ] FEATURE: Trunk is red on 3 StopOnlyWaits/PluginPins tests (test_builders_running_with_nothing_queued_end_the_turn, test_a_monitor_armed_with_nothing_queued_ends_the_turn, test_GuardFriction_an_update_is_never_covered_by_a_pin): they fail with trunk… (f-7e8b5383 discovered) — whole text: audits/T-3123.finding-7e8b5383.md
- [ ] FEATURE: T-6757 audit nit: a malformed Stop/SubagentStop/SessionEnd skips _typed_end (hooks.py:205), so that thread's typing stamps stay running until a clean Stop (f-8f302b15 discovered)
- [ ] FEATURE: T-6757 audit nit: on the bad-input path _typed_done searches the raw payload incl. tool_input for the bg job id (hooks.py:3204); clear the stamp without a task when bad (f-64311cc5 discovered)
- [ ] FEATURE: T-6757 audit nit: each hook event parses the payload twice (_unreadable hooks.py:175 and _run_body); parse once and measure (f-21b8923f discovered)
- [ ] FEATURE: One guard for 'nobody can answer a prompt': hooks.py _ask_denial (project autonomy, paused, headless) and the Bash state guard (effective_autonomy, headless) are two rules; unify them behind one helper (f-56afbab4 discovered)
## Build vs reuse
Reuses the Stop hook's reply gates (hooks.py: _claims_gate, the clause check), the friction digest (friction.py), the ledger and global events, the next-request predictor (the self-running line reports it), the blind-spots lens and standing-intent; new: a misses store, one check function per class, and the boundary review.
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Runtime Sampo agent behavior: `plugin/lib/sampo/core.py` and `plugin/lib/sampo/hooks.py` detect user pointing-out messages, append a miss ledger to `.sampo/tasks/<task>/misses.jsonl`, run turn-end self-checks grouped by miss class, and produce a next-ask review when `plugin/lib/sampo/lanes.py` mark…
- Foreman UI behavior: `mods/foreman-ui` / `plugin/templates/web/index.html` displays the miss ledger and reviews via MCP events from `plugin/templates/mcp-server/server.py`, while the agent only emits `miss`, `self_check`, and `review` events.
- Harness/acceptance behavior: `plugin/tests/bench_hooks.py`, `plugin/lib/sampo/train.py`, and `plugin/lib/sampo/workflowlint.py` treat pointing-out messages as miss-ledger fixtures and verify turn-end checks and task-boundary review as lint/acceptance gates.
- Documentation/research protocol: `.sampo/research/` and `docs/` define the miss taxonomy and next-ask review procedure, with no live hook yet beyond `plugin/bin/sampo` commands.
Approaches:
- Add `plugin/lib/sampo/selfaware.py` with `MissLedger`, `classify_miss`, `turn_end_self_checks`, and `next_ask_review`; call `classify_miss` from a user-message hook in `plugin/lib/sampo/hooks.py`, write `.sampo/tasks/<task>/misses.jsonl`, and call `next_ask_review` from `plugin/lib/sampo/lanes.py` …
- Keep the ledger in `fm` task state instead of a new file: update `.sampo/tasks/<task>/state.json` through `plugin/lib/fmguard.py` / `plugin/lib/fmcli.py`, validate with `fm doctor`, and let `plugin/lib/sampo/core.py` read `state.json["misses"]` for turn-end self-checks.
- Make Sampo’s LLM/agent loop own it: expose an internal tool or prompt in `plugin/lib/sampo/core.py` to record `miss_class` from user pointing-out text, then inject a turn-end prompt after each assistant turn and a next-ask prompt at the `lanes.py` boundary.
- Build it as event/UI-first: emit `miss_ledger`, `turn_end_self_check`, and `next_ask_review` events from `plugin/lib/sampo/hooks.py` to `mods/foreman-ui` through `plugin/templates/mcp-server/server.py`, while `plugin/lib/sampo/core.py` persists the ledger and `plugin/lib/sampo/workflowlint.py` chec…
Failure modes:
- `plugin/lib/sampo/hooks.py` classifies normal user instructions as pointing-out messages, so `misses.jsonl` fills with false misses and turn-end self-checks are emitted for miss classes like `style` or `scope` that were never user-reported.
- `plugin/lib/sampo/lanes.py` detects a task boundary on every turn or misses it when the user continues the same thread, causing `next_ask_review` to fire too often or not at the required boundary.
- Turn-end self-checks in `plugin/lib/sampo/core.py` run after the assistant response is already sent, so they only annotate the miss instead of changing the current turn behavior.
- Ledger schema in `.sampo/tasks/<task>/misses.jsonl` lacks fields required by `plugin/lib/sampo/workflowlint.py` or `fm doctor`, so `turn_end_self_checks` cannot group by `miss_class` and `mods/foreman-ui` cannot render the ledger.
## Dissent
- [x] rival reading: Runtime Sampo agent behavior: `plugin/lib/sampo/core.py` and `plugin/lib/sampo/hooks.py` detect user pointing-out messages, append a miss ledger to `.sampo/tasks/<task>/misses.jsonl`, run turn-end self-checks grouped by miss class, and produce a next-ask review when `plugin/lib/sampo/lanes.py` mark… — answered: adopted: this is the chosen reading. The hooks in `plugin/lib/sampo/hooks.py` and `core.py` record misses and run turn-end checks while the work happens, for: rival reading: Runtime Sampo agent behav…
- [x] rival reading: Foreman UI behavior: `mods/foreman-ui` / `plugin/templates/web/index.html` displays the miss ledger and reviews via MCP events from `plugin/templates/mcp-server/server.py`, while the agent only emits `miss`, `self_check`, and `review` events. — answered: rejected: the Foreman UI is a view over the persisted ledger, not where misses are recorded, and events can come after persistence exists, for: rival reading: Foreman UI behavior: `mods/foreman-ui` /…
- [x] rival reading: Harness/acceptance behavior: `plugin/tests/bench_hooks.py`, `plugin/lib/sampo/train.py`, and `plugin/lib/sampo/workflowlint.py` treat pointing-out messages as miss-ledger fixtures and verify turn-end checks and task-boundary review as lint/acceptance gates. — answered: adopted: test_self_aware and the fixtures check the classes and the predictor capture, but workflowlint does not gate runtime checks, since the checks are not lint-shaped, for: rival reading: Harness…
- [x] rival reading: Documentation/research protocol: `.sampo/research/` and `docs/` define the miss taxonomy and next-ask review procedure, with no live hook yet beyond `plugin/bin/sampo` commands. — answered: rejected: docs alone are the rule-without-a-check that failed the user's evening, for: rival reading: Documentation/research protocol: `.sampo/research/` and `docs/` define the miss taxonomy and next…
- [x] rival approach: Add `plugin/lib/sampo/selfaware.py` with `MissLedger`, `classify_miss`, `turn_end_self_checks`, and `next_ask_review`; call `classify_miss` from a user-message hook in `plugin/lib/sampo/hooks.py`, write `.sampo/tasks/<task>/misses.jsonl`, and call `next_ask_review` from `plugin/lib/sampo/lanes.py` … — answered: adopted: one new module holds the ledger, the classifier, the turn-end checks and the boundary review, which is the approach chosen above, for: rival approach: Add `plugin/lib/sampo/selfaware.py` wit…
- [x] rival approach: Keep the ledger in `fm` task state instead of a new file: update `.sampo/tasks/<task>/state.json` through `plugin/lib/fmguard.py` / `plugin/lib/fmcli.py`, validate with `fm doctor`, and let `plugin/lib/sampo/core.py` read `state.json["misses"]` for turn-end self-checks. — answered: rejected: fm state is scoped to one task and has no per-day or cross-task counts, so the ledger stays in its own misses.jsonl file, for: rival approach: Keep the ledger in `fm` task state instead of …
- [x] rival approach: Make Sampo’s LLM/agent loop own it: expose an internal tool or prompt in `plugin/lib/sampo/core.py` to record `miss_class` from user pointing-out text, then inject a turn-end prompt after each assistant turn and a next-ask prompt at the `lanes.py` boundary. — answered: rejected: a model reading every turn would make the checks advisory, while proof has to decide, and most classes are measurable without a model, for: rival approach: Make Sampo’s LLM/agent loop own i…
- [x] rival approach: Build it as event/UI-first: emit `miss_ledger`, `turn_end_self_check`, and `next_ask_review` events from `plugin/lib/sampo/hooks.py` to `mods/foreman-ui` through `plugin/templates/mcp-server/server.py`, while `plugin/lib/sampo/core.py` persists the ledger and `plugin/lib/sampo/workflowlint.py` chec… — answered: rejected: events and UI come after the persisted ledger, so building event-first would leave nothing to count when the user checks, for: rival approach: Build it as event/UI-first: emit `miss_ledger`…
