---
id: T-4188
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: [T-4181]
source: user
created: 2026-11-11T05:49:45Z
updated: 2026-11-14T18:29:17Z
base: 8337079897eabca5efd6cde8780df9728e24b11e
verified: strong
unproven: [meaning]
---
# FEATURE!: the user's side of the state: a concerns ledger that orders the work (from…
## Raw request
> FEATURE!: the user's side of the state: a concerns ledger that orders the work (from reading all 575 of the user's messages myself, 2026-11-11; notes ~/.cache/claude-ops/steer-analysis/my-read-notes.md). Sampo is task-centric: every gate asks whether a task's evidence is complete, none asks whether what the user is waiting to see is fixed, visible and delivered; selfcheck.py is a hand-written list of past complaints whose output is a note the agent ignores (this session ignored '29 of the user's asks aren't landed' for hours). Build: each user ask, complaint or status question becomes or joins a concern (the steer meter's reader, T-4181, returns concern, surface and repeat_of in the same call); a concern stays open until its surface proof is given to the user (pushed, deployed, link, screenshot, measured number), not when its task closes; open concerns order the queue (repeats first), not a note; sampo next and the reply's first line name the oldest; sampo concerns lists them. Works on any project; no hard-coded check list
## Interpretation
Reading 1 (taken): Sampo gets the user's side of the state. A concern is one thing the user wants to see or is bothered by; it is opened or joined when their message is read (T-4181's steermeter rows carry concern, surface, repeat_of), stays open until its surface proof has been given to them, and open concerns decide what is worked next. Reading 2 (ruled out): more self-check lines: selfcheck.py is a hand-written list of past complaints printed as a note, and a note loses to the agent's focus (this session read "29 of the user's asks aren't landed" for hours and worked another order).
Evidence (a direct read of 575 user messages with the agent's words before each, two projects): most agent words before a user message were task bookkeeping or "Waiting on ..."; "why isn't it pushed" 6 times, "why is the CPU at 100%" 5, "where can I see it / what is the link" 9, the same device bug 11 times while its unit tests were green; "I shouldn't need to say this" about 15 times in two days, each answered by an instance fix.
A complete version has:
- plugin/lib/sampo/concerns.py: concerns derived from steermeter rows (one concern per chain of repeat_of; fields: id, text, surface, opened, last_said, times said, linked task ids, state open|shown, proof). Linking: a task whose brief was captured from that message (the capture ledger event carries the prompt's time and session) or that names the concern id. Stored write-once as events in the project's state (concerns.jsonl), folded on read.
- Shown, not closed: `sampo concerns show ID --proof "<what the user can now see: a URL, a pushed ref, a deploy or build id, a screenshot path, a measured number>"` sets state shown; closing the linked task does NOT. A proof must name something checkable: a ref is checked against the remote-tracking branch, a URL or path must exist/answer, a number must come with its command; else refused with the reason.
- Structure, not a note: core.order_queue puts tasks linked to open concerns first, most-said first, then oldest (dependencies and the baseline/security hoists still win); `sampo next` names the top concern and its task as the required action; `sampo queue` shows the concern beside the task.
- `sampo concerns` lists open ones (times said, age, surface, task, state) and `--json`; `sampo status` gets one line: open concerns, the oldest, how many were said twice or more.
- The Stop hook's reply check (existing needs_user / drive path): when a concern opened this turn has neither a linked task nor a proof nor an answer logged (`sampo concerns answer ID "<text>"` for a pure question), the drive continues the session once with "the user asked X this turn and it has no task, proof or answer".
- selfcheck.asks_waiting reads the concerns (not the source=user briefs) so one number means one thing.
- Any project, no hard-coded complaint list; nothing on a hook's latency path calls a model (the reader already ran in T-4181's detached tick); works with no steermeter rows (empty ledger, the old order).
## Assumptions (confidence)
## Acceptance criteria
- [x] messages about one thing fold into one concern with its count, and a task close does not close it — verify with `python3 plugin/tests/run.py test_concerns -k fold`
- [x] only a checkable surface proof marks a concern shown — verify with `python3 plugin/tests/run.py test_concerns -k proof`
- [x] tasks linked to open concerns are ordered first, most-said first, and sampo next names the top one — verify with `python3 plugin/tests/run.py test_concerns -k order`
- [x] a concern opened this turn with no task, proof or answer holds the stop once — verify with `python3 plugin/tests/run.py test_concerns -k hold`
- [x] queue and self-check suites stay green — verify with `python3 plugin/tests/run.py test_queue_preview test_selfcheck`
## Non-goals
## Approach (options → choice → why)
1) A concerns module folded from steermeter rows, with surface-proof state, queue ordering and a Stop-hook hold; fails if: the model's repeat_of links are wrong and unrelated asks merge, so a concern can be split (`sampo concerns split`) and links are shown wherever a concern is.
2) Keep task-centric state and raise the priority of source=user briefs; fails if: an ask still closes on tests while the user cannot see it, and repeats are invisible; this is today's behaviour plus a sort key.
3) use what exists: steermeter rows (T-4181), core.order_queue and its hoists, selfcheck.asks_waiting, the capture event's prompt link, sampo clauses (unaccounted clauses of the last request), hooks' drive/needs_user path; likely outcome: choice 1 is a fold over rows plus three call sites.
4) do less: only `sampo concerns` as a list; fails if: a list is a note again.
Choice: 1 on 3 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_concerns.py from fake steermeter rows: a chain of repeat_of is one concern said N times; a closed task leaves it open; a checkable proof shows it, an uncheckable one is refused
2. [x] concerns.py: fold, link to tasks, show/answer/split events, proof checks
3. [x] queue order and sampo next/queue/status lines; selfcheck.asks_waiting on concerns
4. [x] the Stop-hook hold for a concern opened this turn with no task, proof or answer; MASTER.md row, verb help; affected check green
## Resume here
## Docs impact
MASTER.md's concerns rows and the verb help were written by the parts (T-4200, T-4201, T-4202); none added at the parent's close
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_concerns -k fold` → exit 0 · Ran 9 tests in 4.8s (1 jobs, 8 at a time; slowest: Fold 2s; cpu 1.2 s) / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:30:01Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns -k proof` → exit 0 · Ran 11 tests in 311.4s (4 jobs, 8 at a time; slowest: Proof 1s, Release 0s, Remeasure 0s; cpu 2.4 s; waited 309 s of 311 s wall for a slot (99%), 898 s summed over jobs) / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:35:15Z)
- (ac 3) `python3 plugin/tests/run.py test_concerns_order` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 15 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:35:21Z)
- (ac 4) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 8 at a time; slowest: ; cpu 3.6 s); 16 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:35:29Z)
- (ac 5) `python3 plugin/tests/run.py test_queue_preview test_selfcheck` → exit 0 · Ran 1 tests in 13.5s (1 jobs, 8 at a time; slowest: QueueQuote 3s; cpu 7.2 s); 23 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:35:45Z)
- (step 1) `python3 plugin/tests/run.py test_concerns` → exit 0 · Ran 17 tests in 12.8s (2 jobs, 8 at a time; slowest: Verbs 3s, Fold 1s; cpu 7.6 s); 58 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:36:00Z)
- (step 2) `python3 plugin/tests/run.py test_concerns test_concerns_repeat` → exit 0 · Ran 17 tests in 13.1s (2 jobs, 8 at a time; slowest: Gate 3s, OrderKey 0s; cpu 7.1 s); 58 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:36:15Z)
- (step 3) `python3 plugin/tests/run.py test_concerns_order test_queue_preview test_selfcheck` → exit 0 · Ran 8 tests in 12.7s (1 jobs, 8 at a time; slowest: Verbs 3s; cpu 7.4 s); 31 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:36:30Z)
- (step 4) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 6.5s (0 jobs, 8 at a time; slowest: ; cpu 3.6 s); 16 more green in the cache / OK [ran] [tree 6e84c416fbd3] [world c30dcdb9a4] (2026-11-14T16:36:38Z)
- (audit intent) `one fm-reviewer pass over concerns.py, core's order, the stop hold, selfcheck and the verb as they stand on the trunk, against the brief's 'a complete version has' list: every bullet is present (fold by repeat chain, shown only by a checked proof, linked tasks ordered first, next/queue/status lines, the hold once, asks_waiting on concerns, empty ledger works, no model on a hook path)` → 1 finding, spot-checked in the code: a capture of any source within 30 minutes links to the user's message (captured in T-4663) [tree 6e84c416fbd3] (2026-11-14T16:36:39Z)
- (audit adversary) `the proof kinds read for forgery and execution: num proofs run an agent-supplied argv with no shell under the guard; path, git and url proofs check existence only` → 5 findings, none a way to run something the guard would refuse; a number proof proves only that the number was typed, a cut or redacted proof is re-run as stored, loose path/ref/url checks, unescaped refuted text, K-id strings in unrelated briefs (all in T-4663) [tree 6e84c416fbd3] (2026-11-14T16:36:39Z)
- (audit edge) `empty ledger, same-second timestamps, a fold event landing before the hold's floor, a concern linked only to a dropped or archived task` → 3 findings: the dropped-task concern stays open for ever with no hold and no order (spot-checked; T-4663); the other two are bounded to one extra hold or one missed repeat [tree 6e84c416fbd3] (2026-11-14T16:36:40Z)
- (audit operator) `the stop-hook path is bounded (early return when nothing was booked, capped tail reads, measured by test_concerns_hold's cost test against 5,000 rows and 50,000 events); selfcheck's fold is cached; status loads briefs twice; concerns.jsonl has no rotation` → pass with two notes captured in T-4663 [tree 6e84c416fbd3] (2026-11-14T16:36:40Z)
- (audit maintainer) `no keyword list reads the user's meaning (repeat decisions come from the meter's model; SURFACE_CMDS is command names); the reverse readers and the two 'open and oldest' summaries repeat each other; no tests for dropped linked tasks or source-unfiltered links` → pass with those gaps captured in T-4663 [tree 6e84c416fbd3] (2026-11-14T16:36:41Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns -k fold` → exit 0 · Ran 9 tests in 1.0s (1 jobs, 8 at a time; slowest: Fold 0s; cpu 0.9 s) / OK [ran] [tree ae10e14ffced] [world c30dcdb9a4] (2026-11-14T18:29:10Z)
- (ac 2) `python3 plugin/tests/run.py test_concerns -k proof` → exit 0 · Ran 11 tests in 1.0s (4 jobs, 8 at a time; slowest: Proof 0s, Release 0s, Remeasure 0s; cpu 1.3 s) / OK [ran] [tree ae10e14ffced] [world c30dcdb9a4] (2026-11-14T18:29:10Z)
- (ac 3) `python3 plugin/tests/run.py test_concerns -k order` → exit 0 · Ran 15 tests in 1.8s (2 jobs, 8 at a time; slowest: Verbs 1s, OrderKey 0s; cpu 1.5 s) / OK [ran] [tree ae10e14ffced] [world c30dcdb9a4] (2026-11-14T18:29:10Z)
- (ac 4) `python3 plugin/tests/run.py test_concerns -k hold` → exit 0 · Ran 16 tests in 1.7s (4 jobs, 8 at a time; slowest: Hold 1s, Release 1s, Reopen 1s; cpu 3.4 s) / OK [ran] [tree ae10e14ffced] [world c30dcdb9a4] (2026-11-14T18:29:10Z)
- (ac 5) `python3 plugin/tests/run.py test_queue_preview test_selfcheck` → exit 0 · Ran 4 tests in 5.1s (1 jobs, 8 at a time; slowest: SelfCheckBehaviour 0s; cpu 4.6 s); 20 more green in the cache / OK [ran] [tree ae10e14ffced] [world c30dcdb9a4] (2026-11-14T18:29:10Z)
- (audit intent) `parent of T-4200, T-4201, T-4202 (landed 2026-11-11): criteria and steps re-run green on today's trunk, one reviewer pass over the code as it stands, findings built as T-4663` → every bullet of the brief's complete-version list is present; one finding (a capture of any source links to the user's message), fixed in T-4663 [tree ae10e14ffced] (2026-11-14T18:29:10Z)
- (audit adversary) `parent of T-4200, T-4201, T-4202 (landed 2026-11-11): criteria and steps re-run green on today's trunk, one reviewer pass over the code as it stands, findings built as T-4663` → num proofs ran any argv, path, git and url proofs checked existence only; none a way past the guard; tightened in T-4663 [tree ae10e14ffced] (2026-11-14T18:29:10Z)
- (audit edge) `parent of T-4200, T-4201, T-4202 (landed 2026-11-11): criteria and steps re-run green on today's trunk, one reviewer pass over the code as it stands, findings built as T-4663` → a concern linked only to a dropped task stayed open for ever (7 on the real ledger), fixed in T-4663; same-second timestamps and an early fold event are bounded to one extra hold [tree ae10e14ffced] (2026-11-14T18:29:10Z)
- (audit operator) `parent of T-4200, T-4201, T-4202 (landed 2026-11-11): criteria and steps re-run green on today's trunk, one reviewer pass over the code as it stands, findings built as T-4663` → the stop-hook path is bounded by its cost test (5,000 rows, 50,000 events); the ledger had no rotation, added in T-4663 [tree ae10e14ffced] (2026-11-14T18:29:10Z)
- (audit maintainer) `parent of T-4200, T-4201, T-4202 (landed 2026-11-11): criteria and steps re-run green on today's trunk, one reviewer pass over the code as it stands, findings built as T-4663` → no keyword list reads the user's meaning; the reverse readers repeat each other; tests for dropped tasks and source-filtered links added in T-4663 [tree ae10e14ffced] (2026-11-14T18:29:10Z)
## Log
- 2026-11-11T05:49:45Z created
- 2026-11-11T06:07:44Z planned: it has criteria and steps
- 2026-11-11T06:07:54Z set depends_on=['T-4181']
- 2026-11-11T06:08:00Z criterion 5 verify: `python3 plugin/tests/run.py test_queue test_selfcheck` → `python3 plugin/tests/run.py test_queue_preview test_selfcheck`
- 2026-11-11T07:33:10Z split into T-4200 (ledger), T-4201 (queue order), T-4202 (stop hold): an L stays in the main thread, three M parts go to builders
- 2026-11-14T16:30:01Z start point recorded late (no focus had kept one): its diff starts at 8337079
- 2026-11-14T18:29:17Z done
## Follow-ups captured
## Lessons
- A ledger of the user's concerns is only as true as its links: a link made by any event of the session lets the agent's own actions stand in for the user's ask (fixed in T-4663); review the linking rule before trusting the counts.
