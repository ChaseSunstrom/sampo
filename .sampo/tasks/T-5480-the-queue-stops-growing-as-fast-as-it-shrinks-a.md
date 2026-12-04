---
id: T-5480
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T00:19:02Z
updated: 2026-11-26T01:50:30Z
base_note: Calibration: this plan states Choice 65% where PERFORMANCE M closes (107) held on the first finish 95% of the time: 30 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
batched_in: T-6695
---
# The queue stops growing as fast as it shrinks: a low review finding or follow-up is…
## Raw request
> PERF: the queue stops growing as fast as it shrinks: a low review finding or follow-up is fixed inside its task or dropped with a reason, not captured as a new task; the report shows tasks made versus closed per day
> CONTEXT: the user, 2026-11-21: "how come kith still has a boat load more tasks to complete? same with you? is it spawning a different subagent every time? why is it so slow? etc.?"
> CONTEXT: the user, 2026-11-21: "like can we allow sampo to create automated hooks at certain points in the process of each repo or something? so the agent doesn't need to do as much? and make more things automated? faster, less hallucinations, etc. etc. etc."
> CONTEXT: measured 2026-11-21: foreman made about 105 task ids a day (T-4950 to T-5475 in 5 days) and landed about 82 a day; kith made about 104 a day and landed about 111; queues 323 (foreman) and 94 plus 63 blocked (kith). Each task costs a cold fm-builder (60-80k tokens, 10-20 min), a reviewer, often a second "review fixes" builder, and a serial close that reruns its verify commands.
## Interpretation
Reading 1 (chosen): extend the existing fold, allowance and held list (T-4743, triggers.py:302-333, 388-422) so growth is bounded by closing. A discovered or followup capture files only while made-today is below closed-today plus a floor, and a low item with no scope match goes onto its host's Follow-ups or is dropped with a logged reason. The made-versus-closed per-day numbers go into the T-5503 report. Reading 2 (ruled out): only tell agents in plugin/agents/*.md to stop noticing. That has no check and Noticed lines are already the channel (cli.py:6136).
## Assumptions (confidence)
## Acceptance criteria
- [ ] with closed-today 1 and made-today at the cap, a discovered capture is held, not filed, and it files from the held list once a task closes; urgent and SECURITY still file at once — verify with `python3 plugin/tests/run.py test_growth_gate -k test_room_follows_closed_today_and_exempt_still_files`
- [ ] a low Noticed line from `sampo research --from-agent` with a file in an open task's scope lands in that task's Follow-ups with a reason and no new task — verify with `python3 plugin/tests/run.py test_growth_gate -k test_low_noticed_appends_with_reason`
## Non-goals
## Approach (options → choice → why)
1) use what exists: lower DAILY_MAX (triggers.py:307) and MIN_ALLOW. Likely outcome: caps filing but ignores whether the queue is shrinking, and the user's own ask to see made versus closed is unmet. Fails if: the queue is already 323 and the cap is still 12 a day per trigger.
2) Add a growth gate in `triggers._room` (triggers.py:419): room = min(allowance - filed_today, max(MIN_ALLOW, closed_today - made_today)), where made and closed come from capture and task_done ledger events. Items over it wait in held-captures.json (drained by drain_due, triggers.py:696; 7-day max wait) or, for a low item (no tag, no bug words, from cmd_research's classifier cli.py:6153), are appended to the host's follow-ups with a capture_folded kind 'dropped' and a reason. Fails if: urgent or SECURITY items get gated (exempt(), triggers.py:328, must still win), or if the held list grows without bound.
3) do less: change fm-builder.md and fm-reviewer.md (Noticed line, agents/fm-builder.md:86) to say fix a low finding in the lane or leave it out. Likely outcome: an unenforced instruction.
Choice 2 (65%): it reuses the held list, which loses nothing, and the report number gives the user the made versus closed measure. Do the agent wording as one added line in step 3.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first: test_growth_gate.py (gate, exempt, held drain, low append)  <- CURRENT
2. [ ] add made_today and closed_today to triggers.py and apply them in _room and fold
3. [ ] mark a low item in cmd_research's classifier and log the reason
4. [ ] one line each in fm-builder.md and fm-reviewer.md; docs/map ops-3
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T00:19:02Z created
- 2026-11-22T01:17:19Z set tier=M
- 2026-11-22T01:17:26Z planned: it has criteria and steps
- 2026-11-22T01:17:28Z plan: files it changes: plugin/lib/sampo/triggers.py, plugin/lib/sampo/cli.py, plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/tests/test_growth_gate.py, docs/map/ops-3.md
- 2026-11-26T01:50:30Z batched into T-6695
## Follow-ups captured
