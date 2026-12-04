# Brainstorm — lens: deepen: simplicity

Earlier brainstorm answers (simplicity):
- The user’s recurring card asks fit three primitives: `read`, `apply`, `undo`; redaction, lease, sealing, and canary checks are safety rules on `apply`, not new verbs.
- The hand baseline is already visible in the gap: count the lead’s current tool calls — reports, launches, reviews, accepts, closes, re-briefs, follow-up capture — then compare against a zero-call replay.
- The token budget should be per pipeline stage, not per brief: the expensive turns are repeated context re-reads, not single card calls.

- **Drive every workflow from one event loop** — FEATURE — value 5 — effort L — risk med — category: autonomy
  Why: the lead still spends turns reading reports, launching reviewers, accepting, polling lands, and closing; the lane pilot and `sampo run` already prove headless pieces exist.
  Done when: a replay of 20 closed tasks completes with zero lead tool calls except user-only, security, or 3-strike events.

- **Make one risk dial choose the whole ceremony** — FEATURE — value 5 — effort L — risk med — category: policy
  Why: the user asks why low-risk work gets the full expensive process; separate autonomy, budget, boring-mode, and ceremony toggles are the same decision split apart.
  Done when: changing one risk value changes model, stages, maxTurns, reviewers, tests, and escalation in one test, with no per-stage toggle left.

- **Replace status polling with one exception inbox** — FEATURE — value 5 — effort M — risk low — category: exceptions
  Why: the goal says the lead should only see a user question, a security call, or a 3-strike block; normal progress is currently lead work.
  Done when: a session waits on one event queue and receives no normal progress events for 10 completed tasks.

- **Make the Board the only state surface** — CLEAN — value 5 — effort M — risk med — category: state
  Why: terminal, task files, reports, lanes, and web UI describe the same run; the Board is already the live snapshot and should be the replay source.
  Done when: deleting secondary status panes and report files leaves a test that replays events to the same Board snapshot.

- **Turn reports into machine verdicts** — CLEAN — value 4 — effort M — risk low — category: handoff
  Why: the lead wastes turns reading prose; per-lens packs and capped reports already reduce text, but the lead should not read reports at all.
  Done when: a lane completes without any report token entering the lead context and its verdict is testable.

- **Use one handoff receipt for every fresh context** — FEATURE — value 4 — effort M — risk low — category: recovery
  Why: resume briefs, one-line startup, short task/lane views, and code-start cards solve the same problem: builders and reviewers need tiny verified state.
  Done when: a recovered lane restarts using only the receipt and passes the same criteria without re-reading the lead’s project block.

- **Close tasks automatically when evidence and land agree** — FEATURE — value 4 — effort M — risk low — category: lifecycle
  Why: closes and trunk-red fixes are listed as lead chores; live land and evidence gates already provide the signals.
  Done when: a green accepted lane closes its task without a lead close call, and red evidence creates a fix task automatically.

- **Collapse cards into three sealed verbs** — CLEAN — value 4 — effort M — risk med — category: cards
  Why: the user’s card requests cluster around read, apply, undo, with redaction, lease, sealing, and canary checks; a growing card pile is complexity, not capability.
  Done when: every active card request in the corpus is expressible as `read`, `apply`, or `undo`, and older verbs are removed from the tool list.

- **Fail every stage with one word** — CLEAN — value 4 — effort S — risk low — category: failure
  Why: `sampo why` and error taxonomy are already on the simplicity list; many failure modes currently require the lead to interpret prose.
  Done when: every stage failure emits one enum — `blocked`, `red`, `exception`, or `user-only` — and a test rejects new free-form failure strings.

- **Cap the whole run with one budget number** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: the user wants incredibly fast and cheap; 13 untyped Opus stages used 101.6 Mtok and 75 general-purpose agents ran per day.
  Done when: a benchmark run exceeds the budget and automatically lowers reviewer model or stage depth without a lead tool call.

- **Replay every run from events** — FEATURE — value 5 — effort L — risk med — category: observability
  Why: recovery, transcript repair, blackstart, and crash-loop quarantine are deferred; a single event log is the simplest state for no-tool-call autonomy.
  Done when: a killed run resumes to the same task and land state by replaying only the event log.

- **Rewrite boring defaults nightly** — FEATURE — value 4 — effort L — risk high — category: self-tuning
  Why: wild — local JARVIS models are free, and the user wants the default to be good without configuration; low-risk patterns can be promoted automatically.
  Done when: one week of closed tasks changes the default risk table with a measured win on saved turns and no safety regression.

- **Turn a sentence into the entire mission** — FEATURE — value 4 — effort L — risk high — category: intake
  Why: wild — the user wants no tool calls and fast brainstorms; intake, planning, briefing, and launching can become one immutable artifact from one sentence.
  Done when: a one-line user sentence produces a full runnable event plan and a test replay completes without manual edits.

- **Publish boring mode as a one-line artifact** — FEATURE — value 3 — effort M — risk med — category: transparency
  Why: wild — assumption: the user would want the fastest safe path visible, not hidden in settings; work in progress is already published.
  Done when: every run artifact includes one line naming the risk, skipped stages, and measured savings.

Next question: Which lead tool calls are the most expensive by tokens, not just count, so the first zero-call path targets the true cost?
Next question: What is the smallest event schema that lets review, fix, accept, and close run without any prose reports?
