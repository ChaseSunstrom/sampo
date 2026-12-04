---
id: T-5568
type: FEATURE
tier: L
status: blocked
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T05:48:40Z
updated: 2026-12-03T12:48:21Z
rival_at: 2026-11-29T20:38:37Z
rival_split: true
batched_in: T-8268
---
# Sampo catches asks before the user makes them (the user, 2026-11-21: 'How come I had to…
## Raw request
> Sampo catches asks before the user makes them (the user, 2026-11-21: 'How come I had to give you all of those steers ... I thought thats part of sampos self awareness, not specific to this repo'; sampo misses shows 0 catches in 30 days): (1) outcome monitors with targets that run each session and at each Stop: accept-to-merge latency, tokens and context per turn and per landed change, builder rework rounds, CPU; a regression captures a task and leads the Next line; (2) a used-or-dead check for every feature (calling cards had 0 recorded calls); (3) a one-step-past pass at intake: what the change shifts (cost to a pricier model, latency, who does the work) and the user's likely next ask, filed when it holds; (4) misses counts every steer (today 5 recorded of about 8); measured by catches per week
## Interpretation
Every user steer is a miss, and `sampo misses` shows 21 misses and 0 catches in 30 days while `sampo steers` (steermeter, 704 messages read) books 259 avoidable steers of 598 in the same window: the miss ledger counts a tenth of what the user actually says (selfaware.note matches only 'why isn't X done' style patterns, selfaware.py:64) and its catch counter reads only `predicted_catch` events (selfaware.py:87), which need a local-model prediction that rarely runs (one next-request-local row in state). Meanwhile the self-check framework (selfcheck.py: `CHECKS`, `Hit(action, tell)`, `act` at selfcheck.py:691) already acted 107 times and told 81 times, but none of that counts as a catch, and a told-only check never changes the outcome.

Today's four steers, and why each got through:
1. Usage running out before the reset: `usage_burn` (selfcheck.py:393) reads burn.json and only TELLS (once a day) with no action; in `sampo next` it sits 15 items deep. The check exists; it neither acts nor leads.
2. Fixes promised, not done: nothing reads the assistant's own commitments. tripwire.py (T-3949) reads builder/reviewer returns on Haiku, detached, advisory; no equivalent reads the lead's last message at Stop. (Captured as a follow-up: needs a model read, not a regex.)
3. Benchmarks on Claude models before Sampo is ready: bench.py:599 (`_turn`), kalevala.py:383 and benchtb.py start `claude -p` arms with no readiness or cost check; only a memory note says local models first.
4. The cost of plain Claude Code: `sampo bench runs` has bare-vs-sampo rows, but no monitor compares Sampo's per-turn overhead (injected context, tokens per landed change) with the bare baseline or with a target.
And used-or-dead: `sampo outcomes --silent` knows 288 of 488 declared outcomes never fired, `sampo usage` knows 286 of 290 features have no situation probe, `sampo wired` finds code nothing reaches; but calling cards' calls.jsonl rows (callcards.py:1210 `_record_call`) carry no real-vs-bench marker, so '0 real calls' cannot be read at all.

Smallest version: four children. (1) Outcome targets: a table of targets with readers (usage run-out, accept-to-merge, rework rounds, tokens per landed change, plain-Claude-Code overhead, CPU) run as self-checks; a regression acts (captures a task) and leads Next. (2) Dead-feature check: a real-use signal per feature (cards first) and a check that files 'wire or retire'. (3) Spend gate: Claude-model benchmark arms refused until the local arm is ready, `--claude-ok WHY` logged. (4) Misses count every steer, and a catch is a check that told or acted before the steer and cleared.
## Assumptions (confidence)
- steers.jsonl rows (steermeter) are current enough to count: the newest row is read at each Stop tick (80%); where the local model is down the rows go stale, and `sampo misses` says how old the newest row is instead of reading it as zero.
- A mechanical word-overlap join (selfaware._held, selfaware.py:196) is accurate enough to call a catch (70%): near-miss test cases; a wrong catch is the failure to watch, so the rule is conservative (2+ shared words and 60% of the ask) and the count shows the matched task id so it can be checked.
- Every reader the targets need is one bounded read of an existing state file (burn.json, the ledger's lane_landed and accepted rows, cpu.json, bench runs) (75%): the bound is a test (under 50 ms).
- Landed FEATURE tasks carry an --outcome signal often enough to cover most dead features (60%): 488 declared; the rest are reported as undeclared, not as alive.
## Acceptance criteria
- [ ] sampo misses shows steers read, catches and told-not-acted with catches per week, and each of today's four steers has a monitor or gate that fires before it (targets, spend gate) — verify with `python3 plugin/tests/run.py test_misses_catches`
- [ ] an auditor pass (Haiku first, Sonnet on a hit) runs each 30 min and at Stop on one compact snapshot (goals and targets, pipeline stage counts and ages, the last steers, Sampo's last advice and what it changed) and answers: what would the user notice is wrong, what will they ask next, which claimed fix did not work; each answer hoists or starts the fix, never a new inbox item beside an open one — verify with `python3 plugin/tests/run.py test_auditor -k Snapshot`
- [ ] every user steer becomes an eval case, stored once: the snapshot from before the steer is kept with its steer; replay runs on the local model only (offline, niced, never Claude, never on the lane critical path), and a case is re-run only when the auditor's prompt or the snapshot builder changed (cached by digest), so an unchanged auditor costs nothing to re-check; the catch rate is a tracked target that must not fall at each change — verify with `python3 plugin/tests/run.py test_auditor -k SteerReplay`
- [ ] proven before it's trusted, with no extra Claude spend: a no-model coverage check first (does the snapshot even hold the signal each held-out steer needed); then the cached local-model replay on a held-out split (at least 50% caught, at most 1 false alarm a day over a replayed week); then 2 days of its normal live runs in shadow (logs only), counted against real steers — verify with `python3 plugin/tests/run.py test_auditor -k HeldOut`
- [ ] cheap and fast: the snapshot is built from state files with no model (under 200 ms, under 3 KB); the model runs only when the snapshot's digest changed since the last pass; Haiku reads it in one call (under 5k tokens, under 20 s), Sonnet only on a hit; cost per day is a target in sampo targets (at most 2% of the day's spend) and a breach halves its rate — verify with `python3 plugin/tests/run.py test_auditor -k Budget`
## Non-goals
- No new model on the Stop path: every child reads state files and git/ledger rows; a model only reads where a child says so (none of the four does).
- No change to what the user's steers are classed as by steermeter (its roots and rules stay): `sampo misses` reads its rows, it does not re-judge them.
- No auto-retirement of a dead feature: the check files 'wire or retire' for a person; it never deletes code.
- No pacing or limits on usage: the monitor acts by capturing a task and leading Next; throttling stays with `sampo budget` and the user's own settings (usage pacing is off by the user's decision, 2026-11-21).
- The promised-fix reader, the one-step-past note at intake and a session-start target line are follow-ups (captured), not part of these four children.
- No second page or dashboard: `sampo targets` prints the table; the numbers also reach `sampo status`.
## Approach (options → choice → why)
Options:
1) Extend the self-check framework (selfcheck.py:134-607 CHECKS, act at :691): each monitor is a `Hit`-returning check with an action argv (`sampo capture --source discovered ...`), a new `targets.py` holds the target table and readers, the misses ledger reads steers.jsonl and the self_tell/self_act events. fails if: checks run only on the Stop hook's 300 s cache (CACHE_S, selfcheck.py:21) and the night tick (night.py:482), so a regression between turns is seen late; a check that reads cost or ledger files on every Stop adds latency (multiply: Stop x sessions x days: each reader must be a bounded read of one state file).
2) use what exists: add no code, point the user at `sampo steers`, `sampo outcomes --silent`, `sampo usage`, `sampo wired`. fails if: that is today's state; 259 avoidable steers in 30 days show nothing reads them for the user, and the four steers above came through every one of these.
3) do less: only fix `usage_burn` to act and lead Next, and count steers in `sampo misses`. fails if: the other three steers (promised fixes, Claude benchmarks, plain Claude Code cost) and used-or-dead stay uncaught; the user's rule is general, not per steer.
4) A model-based 'what will the user ask' predictor on every Stop (ahead.py, foresight). fails if: it needs a local model that is stopped on this machine (memory: no local models here), predictions have 0 catches so far, and a model call per Stop multiplies cost; proofs and counters decide, models advise.
Choice 1 (78%): every piece is a bounded state read with a stated target, so a regression is measurable and a catch is countable; models stay out of the hot path. The promised-fix reader is the one part that needs a model read (a Haiku tripwire.start-style detached read of the Stop message); it is captured as its own task, not a child, because its design (what counts as a promise, the probe that verifies it) needs its own plan. Children: D1 targets (M), D2 dead features (M), D3 spend gate (S), D4 catch ledger (M).
## Risks and rollback
- Alert flood: every monitor acts through selfcheck.act (30 min backoff, 3 a day per check), each target and the dead-feature check file at most one task a day, and held captures wait on the 12 a day discovered allowance (observed today).
- Latency on the Stop hook: checks run behind CACHE_S (300 s) and each reader is time-bounded in a test; a reader that cannot read is skipped, never a crash (selfcheck.py:81).
- A wrong target number files noise: targets live in plugin/data/targets.json, a data edit with no code change; an unmeasured target reports 'unmeasured', never 'ok'.
- The spend gate blocks a legitimate Claude run: `--claude-ok WHY` runs it and leaves a spend_shift ledger row. Rollback for each child is removing its CHECKS line or its one gate call.
## Execution prompt
## Steps
1. [ ] children T-5709 (targets, usage run-out acts), T-5710 (dead features, cards real calls), T-5711 (spend gate), T-5712 (misses and catches); the promised-fix reader is captured as a follow-up; then read sampo misses for a week and compare catches  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T05:48:40Z created
- 2026-11-22T06:33:12Z planned: it has criteria and steps
- 2026-11-22T06:33:13Z set status=planned
- 2026-11-26T02:05:51Z steer 2026-11-25: the user asks why Sampo misses unknown unknowns in general, not per problem. Detectors per past miss only catch known knowns (T-3478's landing-rate check was built and still only printed 'sampo lane land 45 lanes'). Replace the 'no model' non-goal: a model-read auditor over a compact state snapshot, with past steers as its eval set.
- 2026-11-26T02:14:24Z criterion 3 text: every user steer becomes an eval case: the snapshot from before the steer is replayed through the auditor, and the catch rate over all recorded steers is a tracked target that must rise at each change to the auditor (no per-miss detector is added instead) → every user steer becomes an eval case, stored once: the snapshot from before the steer is kept with its steer; replay runs on the local model only (offline, niced, never Claude, never on the lane critical path), and a case is re-run only when the auditor's prompt or the snapshot builder changed (cached by digest), so an unchanged auditor costs nothing to re-check; the catch rate is a tracked target that must not fall at each change
- 2026-11-26T02:14:25Z criterion 4 text: proven before it's trusted: the steer replay splits recorded steers into a tuning set and a held-out set; the auditor ships only when it catches at least 50% of held-out steers with at most 1 false alarm per day over a replayed week; then it runs 2 days in shadow (logs, no action) and its live catches and false alarms are counted against real steers → proven before it's trusted, with no extra Claude spend: a no-model coverage check first (does the snapshot even hold the signal each held-out steer needed); then the cached local-model replay on a held-out split (at least 50% caught, at most 1 false alarm a day over a replayed week); then 2 days of its normal live runs in shadow (logs only), counted against real steers
- 2026-11-26T02:14:26Z steer 2026-11-25: no usage spent on repeat eval runs; replay is local-model, digest-cached, run only on change
- 2026-11-29T23:24:55Z batched into T-8268
- 2026-12-03T12:48:21Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The criteria and the plan describe different work. Criteria 2–5 require a periodic Haiku/Sonnet auditor, snapshot, steer eval cases, local replay, held-out split and 2 days of shadow runs. No child (T-5709–5712) builds any of it, the non-goals say no child reads a model, and Approach 4 argues…
- HIGH: The auditor criteria depend on things the plan says are unavailable or unspecified. Replay is local-model only, but "no local models here". The 50% held-out catch rate also doesn't prove the Haiku/Sonnet auditor works if a different model is measured. A 30-minute Claude pass adds spend after …
- HIGH: The raw request is only partly covered. Item (3), the one-step-past intake pass, is deferred to a follow-up. The promised-fix steer (#2) gets no monitor or gate, yet criterion 1 requires each of today's four to fire beforehand. Named monitors are also thin: "per turn" context and tokens, and …
- HIGH: The catch definition can inflate the headline metric. "A check that told or acted before the steer and cleared", joined by 2 shared words and 60% overlap, can count a tell the user ignored and then had to steer about anyway. That is a miss, and "cleared" is undefined. — Count a catch only whe…
- MEDIUM: Criterion 1 is verified by one test, `test_misses_catches`, which cannot show that the four monitors and gate fire before their steers, or that targets lead Next. The spend gate also names three launch sites and may miss others. — Replay each of the four incidents from fixture state in test…
- MEDIUM: Dead-feature detection rests on declared outcomes (the plan's 60%), and cards lack a real-versus-bench marker, so existing rows read as unknown. Filing "wire or retire" on that data could flood the 12-a-day discovered allowance and starve target regressions. — Add the marker first, start an…
Verdict: rethink — the acceptance criteria require a model-based auditor that the approach, non-goals and children exclude, so the scope has to be reconciled with the user before code is written.
## Dissent
- [ ] HIGH: The criteria and the plan describe different work. Criteria 2–5 require a periodic Haiku/Sonnet auditor, snapshot, steer eval cases, local replay, held-out split and 2 days of shadow runs. No child (T-5709–5712) builds any of it, the non-goals say no child reads a model, and Approach 4 argues…
- [ ] HIGH: The auditor criteria depend on things the plan says are unavailable or unspecified. Replay is local-model only, but "no local models here". The 50% held-out catch rate also doesn't prove the Haiku/Sonnet auditor works if a different model is measured. A 30-minute Claude pass adds spend after …
- [ ] HIGH: The raw request is only partly covered. Item (3), the one-step-past intake pass, is deferred to a follow-up. The promised-fix steer (#2) gets no monitor or gate, yet criterion 1 requires each of today's four to fire beforehand. Named monitors are also thin: "per turn" context and tokens, and …
- [ ] HIGH: The catch definition can inflate the headline metric. "A check that told or acted before the steer and cleared", joined by 2 shared words and 60% overlap, can count a tell the user ignored and then had to steer about anyway. That is a miss, and "cleared" is undefined. — Count a catch only whe…
- [ ] MEDIUM: Criterion 1 is verified by one test, `test_misses_catches`, which cannot show that the four monitors and gate fire before their steers, or that targets lead Next. The spend gate also names three launch sites and may miss others. — Replay each of the four incidents from fixture state in test…
- [ ] MEDIUM: Dead-feature detection rests on declared outcomes (the plan's 60%), and cards lack a real-versus-bench marker, so existing rows read as unknown. Filing "wire or retire" on that data could flood the 12-a-day discovered allowance and starve target regressions. — Add the marker first, start an…
- [ ] rival reading: The likeliest ask is to make `sampo misses` / `sampo catches` in `plugin/lib/sampo/cli.py` score proactive “catches” from a one-step-past intake pass: `plugin/lib/sampo/core.py` files a likely next ask when a change shifts model cost, latency, or work ownership, and a later user steer in `plugin/li…
- [ ] rival reading: “Used-or-dead” is a feature-adoption audit: every feature/call card must have recorded invocations from the event stream in `plugin/lib/sampo/hooks.py` or guard logs in `plugin/lib/fmguard.py`, and `fm doctor`/`sampo` through `plugin/lib/fmcli.py` should report features with 0 calls as dead, not me…
- [ ] rival reading: “Misses” is steer accounting: every user steer is a `steer` event in `plugin/lib/sampo/hooks.py`; a miss is a steer that had no earlier filed catch; the “5 recorded of about 8” case means unrecorded steers are currently not counted, so catches/misses per week will be wrong.
- [ ] rival approach: Add a small event schema (`catch`, `steer`, `metric`, `feature_call`) to `plugin/lib/sampo/hooks.py` and persist it under `.sampo/tasks/` or `.sampo/research/` through `plugin/lib/sampo/core.py`; compute `catches_per_week` by time-window matching a `steer` to the most recent `catch`, exposing it in…
- [ ] rival approach: Add a `used_or_dead` audit in `plugin/lib/fmcli.py` or `plugin/lib/sampo/cli.py` that scans the feature/call-card registry and joins it to recorded `feature_call` events from `hooks.py`; `fm doctor` should list each feature with its call count and mark 0-call features such as calling cards as dead.
- [ ] rival approach: Add a one-step-past intake pass in `plugin/lib/sampo/core.py` that evaluates shift signals—model price, latency, work ownership—and files a `catch`/likely-next-ask only when the heuristic holds; extend `plugin/tests/e2e/roundtrip.py` and `plugin/tests/bench_hooks.py` to assert Stop metrics, catch/s…
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- The likeliest ask is to make `sampo misses` / `sampo catches` in `plugin/lib/sampo/cli.py` score proactive “catches” from a one-step-past intake pass: `plugin/lib/sampo/core.py` files a likely next ask when a change shifts model cost, latency, or work ownership, and a later user steer in `plugin/li…
- “Outcome monitors” are target-backed SLIs emitted by `plugin/lib/sampo/hooks.py` at session start and `Stop`, using values from `plugin/lib/sampo/train.py` for accept-to-merge and landed-change metrics, `plugin/lib/sampo/lanes.py` for builder rework, and hook payloads for tokens/context/CPU; a brea…
- “Used-or-dead” is a feature-adoption audit: every feature/call card must have recorded invocations from the event stream in `plugin/lib/sampo/hooks.py` or guard logs in `plugin/lib/fmguard.py`, and `fm doctor`/`sampo` through `plugin/lib/fmcli.py` should report features with 0 calls as dead, not me…
- “Misses” is steer accounting: every user steer is a `steer` event in `plugin/lib/sampo/hooks.py`; a miss is a steer that had no earlier filed catch; the “5 recorded of about 8” case means unrecorded steers are currently not counted, so catches/misses per week will be wrong.
Approaches:
- Add a small event schema (`catch`, `steer`, `metric`, `feature_call`) to `plugin/lib/sampo/hooks.py` and persist it under `.sampo/tasks/` or `.sampo/research/` through `plugin/lib/sampo/core.py`; compute `catches_per_week` by time-window matching a `steer` to the most recent `catch`, exposing it in…
- Add an `OutcomeMonitor` runner in `plugin/lib/sampo/hooks.py` or `plugin/lib/sampo/core.py` for session/Stop: sample tokens/context/CPU from hook payloads, read accept-to-merge and landed-change counters from `plugin/lib/sampo/train.py`, count builder rework from `plugin/lib/sampo/lanes.py`, compar…
- Add a `used_or_dead` audit in `plugin/lib/fmcli.py` or `plugin/lib/sampo/cli.py` that scans the feature/call-card registry and joins it to recorded `feature_call` events from `hooks.py`; `fm doctor` should list each feature with its call count and mark 0-call features such as calling cards as dead.
- Add a one-step-past intake pass in `plugin/lib/sampo/core.py` that evaluates shift signals—model price, latency, work ownership—and files a `catch`/likely-next-ask only when the heuristic holds; extend `plugin/tests/e2e/roundtrip.py` and `plugin/tests/bench_hooks.py` to assert Stop metrics, catch/s…
Failure modes:
- If `catch` is only computed in the UI under `mods/foreman-ui` or printed by `sampo misses` without a persisted record in `.sampo/tasks/` or `.sampo/research/`, the 30-day catch count remains 0 and cannot be scored against later steers.
- If the Stop monitor only appends raw rows but does not compare targets in `fmguard.py` or write a regression task through `lanes.py`, the “regression captures a task and leads the Next line” requirement is unmet even when `bench_hooks.py` passes.
- If `used-or-dead` scans files, feature names, or UI templates instead of recorded `feature_call` events from `hooks.py`, calling cards can show 0 recorded calls while the audit still reports them as alive.
- If steer detection only counts explicit recorded steers or keyword matches, the missing steers remain invisible; misses per week undercounts unless every user correction/interruption is emitted as a `steer` before the next Sampo action.
