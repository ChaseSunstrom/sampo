---
id: T-3867
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-3921, T-3922, T-3923]
source: user
created: 2026-11-08T06:33:24Z
updated: 2026-12-03T12:47:45Z
batched_in: T-6688
---
# Calling cards for big models too: one Sampo verb (a macro) that does a whole routine…
## Raw request
> Calling cards for big models too: one Sampo verb (a macro) that does a whole routine Claude now does by hand in many tool calls (hand-close a merged task: read its brief, diff and gaps, draft the close fields, run the finish; triage a left-out lane; record a builder's report), returning only a short result, so tokens and turns aren't spent on the mechanics. Mined from the session transcripts (the same multi-call sequence across sessions), each verified like Louhi's calling cards, and named by the skill that covers the judgment around it. User 2026-11-08: 'maybe we also need calling cards or something for bigger models like you too, where it can act as like a tool call that can do a bunch of things automatically so tokens/whatever aren't wasted'
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo repeats --sequences lists the multi-call routines from the event log and transcripts (main and subagents), each with calls, sessions and an example, ranked by calls saved — verify with `python3 plugin/tests/run.py -k test_repeats`
- [ ] the top routines from that list each end in one call: their verb does the next step itself, or sampo do NAME runs it with a short result — verify with `python3 plugin/tests/run.py -k test_macros`
- [ ] session and subagent start carry one line (≤ 300 chars) naming the macros that fit, and a PostToolUse note names the one call when a known by-hand routine is under way — verify with `python3 plugin/tests/run.py -k test_macros`
- [ ] the same macros reach Sampo Code (local models) and sampo mcp with the same short output — verify with `python3 plugin/tests/run.py -k test_macros`
## Non-goals
## Approach (options → choice → why)
A complete version has: sequences mined from every session's tool calls (main and subagents, this project and others), ranked by calls a fix would save; each top routine folded into the verb it belongs to (the verb does the next step itself) or, with no home verb, a macro run as one command with a short result; one registry reachable as a sampo verb (Claude via Bash), an MCP tool (sampo mcp) and a Sampo Code tool (local models get the ones their window can use); an always-loaded line at session and subagent start naming the macros that fit and what was done by hand last week; a PostToolUse nudge when a known by-hand sequence is under way; use measured (macro runs vs by-hand repeats, per week); every macro step still passes the Ward.

1) do less: hand-write five macros for the routines seen today (steer a remote session, close a task's criteria, read usage, hand-close, land-and-sync). likely outcome: those five get faster; fails if: the next routines go unseen, which is the original miss (nothing measured them). confidence 60%.
2) A macro registry first (`sampo do NAME`), mined later. likely outcome: a home for macros quickly; fails if: it fills with guesses instead of measured routines, and duplicates verbs that should have done the step themselves.
3) Fold routines into existing verbs only (sampo task finish proves the tests the task added when no proof exists; the guard focuses a lane's only task itself, T-3904; sampo budget prints weekly % and the projection, T-3902). likely outcome: fewest new concepts; fails if: a routine spans verbs or machines (steering a remote session) and has no home verb.
4) use what exists: repeats.py already mines command shapes from briefs and its --forge drafts project skills; sampo which answers "Solved before"; callcards serve small models; the event log holds every tool call. Extend repeats to tool-call sequences from the event log and transcripts, fold the top routines into their verbs (3), and give the rest a thin `sampo do` built on the same repeats records. likely outcome: measured routines, most absorbed by verbs, the rest one call; fails if: transcripts are too noisy to normalize (then shape on the Bash command's first words, as repeats.shape does).

Choice 4 (75%): it measures before it builds (the miss behind the request), reuses repeats' shape and forge, and keeps new surface to one verb. 1 and 2 build before measuring; 3 is a part of 4.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] sequence mining in repeats (event log + transcripts)  <- CURRENT
2. [ ] fold the top routines into their verbs
3. [ ] sampo do for the rest; registry in plugin/macros
4. [ ] start line + PostToolUse nudge; use measured
5. [ ] MCP and Sampo Code reach; docs
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-08T06:33:24Z created
- 2026-11-08T06:37:51Z grounding 2026-11-08 (76 transcripts of this project, 64,177 tool calls, scratchpad seqmine.py): grep 9,906, sed 7,083, python3 4,555, Edit 4,408, Agent 1,810, sampo task evidence 1,523, sampo task set 1,485; the top 3- and 4-call sequences are all grep/sed exploration (grep → sed → grep 1,084): reading code by hand is the biggest repeated routine, though Sampo's zero-token instruments (sampo which --instruments: sym, fail, logs, data, trace) and sampo outline exist; so the first macros are a code-lookup one (where X is defined and its body, callers, tests, in one capped call) and the close/evidence routines, and the instruments need the same load-at-the-moment routing as skills
- 2026-11-08T07:05:36Z steer (user 2026-11-08): the macros must work for small models too: one registry of macros, each reachable as a sampo verb (Claude through Bash), an MCP tool (sampo mcp, any harness) and a Sampo Code tool (local models), with the same short output; small models get the ones their window and tool skill can use, and Louhi's calling cards (verified generators small models call) are the same idea from the other side, so the two share one registry rather than two
- 2026-11-08T07:49:08Z steer 2026-11-08 07:55 UTC: 'for repetitive things you find yourself doing, maybe make a self aware skill that's always loaded or something if it doesnt exist, make call cards that do things automatically and quickly, instead of you running a bunch of commands'. Seen this hour: steering the JARVIS session took 4 calls (capture-pane, send-keys, a wait, a transcript grep to confirm it landed); closing a task's criteria took 4 (ac edit, evidence, ac check ×2, each a separate call); reading weekly usage took 3 (the Ward blocks python on Sampo's modules; no verb prints it)
- 2026-11-08T08:01:08Z planned: it has criteria and steps
- 2026-11-08T15:08:23Z set depends_on=['T-3921', 'T-3922', 'T-3923']
- 2026-11-08T15:08:23Z split: parts T-3921 (mining), T-3922 (lane accept, recover --all, sampo do), T-3923 (start line, nudge, MCP and Sampo Code reach); this task closes when they land
- 2026-11-26T01:50:26Z batched into T-6688
- 2026-12-03T12:47:45Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
