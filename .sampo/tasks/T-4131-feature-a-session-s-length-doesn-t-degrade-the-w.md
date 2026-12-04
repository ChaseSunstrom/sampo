---
id: T-4131
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-10498, T-10501, T-10502, T-10504]
source: user
created: 2026-11-10T14:53:12Z
updated: 2026-12-04T00:57:28Z
rival_at: 2026-12-03T19:02:09Z
rival_split: true
---
# FEATURE!: a session's length doesn't degrade the work: (1) promises tracked: each…
## Raw request
> FEATURE!: a session's length doesn't degrade the work: (1) promises tracked: each reply's 'Next:' is recorded and the next turn that doesn't start it is told 'you said X next' (2026-11-10: the re-score was promised, not started, until the user asked); (2) after each compaction Sampo re-injects from its own state, not the summary, the user's last asks verbatim, open promises and standing steers (the earlier neuralese-layer ask was lost until the user raised it again); (3) every limit in force is listed with when, why and who set it (economy text, pace drops, lane max, budget caps, plugins like ponytail) and one set by a steer is re-checked when it has held a day (pace drops went back on 2026-11-08 and held the session lean for two days; the user: 'it feels like youre being held back'); (4) measured: steers per user message by session age and compaction count, failing when it rises. CONTEXT: the user, 2026-11-10: "it shouldn't matter how long the session runs, sampo should be good enough to where it doesn't matter, but it feels like youre being held back"; session 46d2 ran 9 days with 65 compactions, median context 160-370k per reply
## Interpretation
Reading 1 (chosen): a long session must not degrade the work, shown by four parts built on what exists: (1) a promise ledger: the Stop hook records the reply's closing 'Next:' line per session, and the next UserPromptSubmit that does not start it (no tool or task event on it yet) is told 'you said X next'; (2) a compaction recap built from Sampo's own state, not the summary: the user's last asks verbatim (the steers book and session prompts), open promises, and the standing steers, added beside the existing _requests_note on a compact SessionStart; (3) a new `sampo limits` verb that lists every limit in force (economy text, pace drops, lane max, budget caps, trigger allowance, plugins like ponytail) with when, why and who set it, and flags one set by a steer once it has held a day; (4) the steer meter (steermeter.py) adds steers per user message by session age and compaction count, and fails (a scorecard/doctor line) when the rate rises with age. Reading 2 (ruled out): a rewrite of capture_promises into a task capturer for every promise: it already files 'I will also' items as tasks (T-0899) and a promise tracker for 'Next:' is a different, lighter, per-session record that must not flood the inbox.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A reply ending in a 'Next: X' line is recorded per session by the Stop hook, and the next prompt hook output names it ('you said X next') while no tool or task event has followed it, and is silent once one has; it works for a sampo code/headless run too, with no model call on the hook path — verify with `python3 plugin/tests/run.py test_session_promises`
- [ ] After a compaction the SessionStart additionalContext carries, from Sampo's own state and inside the existing context cap, the user's last asks word for word, the open promises and the standing steers, and the whole context stays within CTX_BUDGET — verify with `python3 plugin/tests/run.py test_compact_recap`
- [ ] `sampo limits` lists every limit in force (economy text, pace drops, lane max, budget caps, trigger allowance, plugins) with when it was set, why and who set it (user, steer or default), flags a steer-set one held at least a day for re-check, and --json is machine readable; it reads state only and never changes a limit — verify with `python3 plugin/tests/run.py test_limits_registry`
- [ ] `sampo steers` also reports steers per message by session age band and by compaction count, from the existing book, and a scorecard or doctor line fails when the rate rises with age beyond the noise floor (MIN_TREND) — verify with `python3 plugin/tests/run.py test_steermeter_age`
- [ ] The gates stay green: the existing suites for the touched files still pass — verify with `python3 plugin/tests/run.py test_compact test_steermeter test_standing_steers`
## Non-goals
## Approach (options → choice → why)
Option 1: one new module plugin/lib/sampo/session_health.py holding the promise ledger, recap builder and limits registry, hooked from hooks.py Stop, UserPromptSubmit and SessionStart, with a thin cli verb and a steermeter extension; likely outcome: one place to test, small hook diffs, hook cost one small file read per turn. Option 2: use-what-exists: extend capture_promises, _requests_note and steermeter in place with no new module; likely outcome: smaller diff but grows 3 already huge files (hooks.py, cli.py) and mixes concerns, harder to test alone. Option 3: do-less: only the promise reminder and the limits listing, skip the recap and the metric; fails if the user's ask (4 parts, a measured rate that fails when it rises) is read as complete: the recap and the metric are the parts that answer 'it shouldn't matter how long the session runs'. Option 4: a local-model judge for 'did this turn start the promise'; fails if it puts a model on the hook path (slow, off-limits on lanes); a deterministic check (any tool call or task event after the reply) is enough. Choice 1 (70%): a new module with deterministic hook-path code (one small JSON file per session, no model call, no subprocess), reusing _requests_note's cap logic, c.steer_rules for standing steers and steermeter's rows for age and compaction buckets.
## Risks and rollback
Risks: a hook-path cost (one small file read per turn, no model, no subprocess; measured before and after); additionalContext over 10 KB turns into a 2 KB preview, so the recap stays inside CTX_BUDGET and is tested at the cap; a false you-said-X-next nag (silent once any tool or task event follows the reply, and once per reply). Limits: the rival asked for a registry the setters write; chosen here is a read-only collector over the real sources plus the ledger's set events for when and who, so no setter is changed in this task (a setter-written registry is a follow-up if a source has no when or who). Transcript-derived promises were ruled out: the format is not ours and a parse on every hook is a cost. Rollback: all four parts are additive (one new module, a verb, a steermeter section); revert the merge and the hooks go back to today.
## Execution prompt
## Steps
1. [ ] Tests first for all four parts (test_session_promises, test_compact_recap, test_limits_registry, test_steermeter_age), each red on trunk today: ground the data in capture_promises (cli.py), _requests_note and the compact SessionStart branch (hooks.py), c.steer_rules and verified_steers (core.py), steermeter rows (steermeter.py), the pace_drops meta (cli.py, budget.py)  <- CURRENT
2. [ ] Promise ledger: record the reply's closing Next line in the Stop hook (beside capture_promises) into a per-session state file; user_prompt_submit adds the one-line 'you said X next' only when no event since the reply started it; clear it when started or replaced; file size and hook cost bounded and tested
3. [ ] Compaction recap: build the last user asks (verbatim, capped), open promises and standing steers from Sampo's own files and add them to the compact SessionStart next to _requests_note, inside CTX_BUDGET and the 10 KB additionalContext limit
4. [ ] sampo limits verb: one registry reading the real sources (pace_drops and economy meta, lane max, budget caps, triggers allowance, installed plugins); each row has value, set_at, why, set_by; a steer-set limit older than a day is flagged; register it in the cli verb table and the help, with a doc line
5. [ ] Steer meter by session age and compaction count, plus the failing-when-rising line in scorecard or doctor; run the touched suites, then sampo check; CHANGELOG line and docs
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-10T14:53:12Z created
- 2026-12-03T19:03:37Z set depends_on=['T-10498', 'T-10501', 'T-10502', 'T-10504']
- 2026-12-04T00:57:28Z blocked: split into M children T-10498 (promise ledger), T-10501, T-10502 and the rest; T-10498 is building in the user wave; the parent closes when its children land
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A durable per-session ledger that Sampo owns, covering promises, asks, steers and limits. It is fed by the hooks (`plugin/lib/sampo/hooks.py`, `fmguard.py`) and re-injected after compaction and on the next turn, with a metric that gates on degradation. All four parts ship, and the point is that beh…
- Mainly a "stop holding back" fix: limits expire or get re-checked, and visibility into what is throttling the session (economy text, pace drops, lane max, budget caps, plugins) matters more than memory. Parts 1, 2 and 4 are support.
- A measurement-first request: build the steers-per-message-by-age-and-compaction metric (4), baseline it on session 46d2, then justify 1–3 against it.
- A context-management request to shrink the 160–370k median context or compact less. This is the least likely, since the ask is about what survives compaction, not how often it happens.
Approaches:
- **Event-sourced ledger.** The Stop hook parses `Next:` from the final reply, UserPromptSubmit records asks and steers verbatim, and `SessionStart(source=compact)` renders from the ledger. It lives in a new module under `plugin/lib/sampo/`, with thin calls from `hooks.py`.
- **Transcript-derived, stateless.** At each hook, re-read the transcript JSONL (incrementally, by byte offset) and compute promises, asks and steers. This backfills 46d2 for free and shares one parser with the metric, but it depends on the transcript format.
- **Promises and steers as tasks.** Reuse the existing `.sampo/tasks/` store and its states, so each `Next:` or ask becomes a lightweight item closed by evidence. You get fm visibility, at the cost of noise in the task list.
- **Limit registry.** Have each limit's setter (pace, lane max in `lanes.py`, budget caps, economy text) write `{value, set_at, why, who}` to one store that readers consult. The alternative is a read-only collector that scrapes current config. The registry is the better of the two, because scraping c…
Failure modes:
- **"Started" is judged wrongly.** Matching `Next:` text against the next turn's prose gives false "you said X next" nags. It needs defined evidence (a tool call, file or task touching X) and release paths: the user redirects, the item is blocked or waiting on the user, a background lane is already d…
- **Non-user text is recorded as user asks or steers.** Task notifications, system reminders, hook feedback, subagent or lane prompts, pasted content and the compaction summary all arrive in user-shaped records. This corrupts both the re-injection in (2) and the denominator and numerator in (4). "Sta…
- **The re-injection becomes another degrader.** Verbatim asks, promises, steers and limits can exceed the hook output cap or add to an already 160–370k context. It needs a byte budget with a visible "N more" pointer. State must be keyed by session id, survive resume or fork, and not leak into parall…
- **The limit and metric parts are hollow.** "Re-checked after a day" could just print a reminder, or silently lift a limit the user wants kept, so it needs an explicit keep, drop or expire decision with a recorded time. Unregistered limits would make the "every limit" list falsely complete. "Failing…
## Dissent
- [ ] rival reading: Mainly a "stop holding back" fix: limits expire or get re-checked, and visibility into what is throttling the session (economy text, pace drops, lane max, budget caps, plugins) matters more than memory. Parts 1, 2 and 4 are support.
- [ ] rival reading: A context-management request to shrink the 160–370k median context or compact less. This is the least likely, since the ask is about what survives compaction, not how often it happens.
- [ ] rival approach: **Transcript-derived, stateless.** At each hook, re-read the transcript JSONL (incrementally, by byte offset) and compute promises, asks and steers. This backfills 46d2 for free and shares one parser with the metric, but it depends on the transcript format.
- [ ] rival approach: **Promises and steers as tasks.** Reuse the existing `.sampo/tasks/` store and its states, so each `Next:` or ask becomes a lightweight item closed by evidence. You get fm visibility, at the cost of noise in the task list.
- [ ] rival approach: **Limit registry.** Have each limit's setter (pace, lane max in `lanes.py`, budget caps, economy text) write `{value, set_at, why, who}` to one store that readers consult. The alternative is a read-only collector that scrapes current config. The registry is the better of the two, because scraping c…
