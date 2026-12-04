---
id: T-6731
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/map/files-1.md, plugin/hooks/ahead-wake, plugin/hooks/hooks.json, plugin/tests/test_ahead_wake.py, plugin/tests/test_docs.py]
depends_on: [T-4532, T-5222, T-5223, T-5224, T-5225, T-5226, T-5227, T-5228, T-5229, T-5230, T-5231, T-5232, T-5234, T-5235, T-5236, T-5237, T-5238, T-5239, T-5240, T-5241]
source: user
created: 2026-11-26T01:50:48Z
updated: 2026-11-26T01:50:48Z
asked: derived
batch: [T-4234, T-4319, T-4320, T-4321, T-4322, T-5233]
inferred_deps: [T-4193]
inferred_why: T-4193: named in its request
---
# Batch: PROGRAMME 3 Foresight: the user never h…; The holds; Nothing sits; Predict, probe, act, score; Built means used,…
## Raw request
> T-4234: PROGRAMME 3 Foresight: the user never has to say it
> T-4319: Milestone m1 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): The holds. Outcome: a session cannot stop on an unanswered concern (T-4202), a repeated report reopens the cause (T-4189), and T-4191 to T-4193 are in
> T-4320: Milestone m3 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): Nothing sits. Outcome: a stalled lane, blocked work, a builder stuck in one call and a wait past 1.5 times its typical length are each noticed and acted on within minutes, on any box (T-3303, T-4226, T-4195)
> T-4321: Milestone m2 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): Predict, probe, act, score. Outcome: before each stop Sampo predicts the user's next steer, runs its probe, acts on a hit and scores the prediction against what the user then says (T-4185)
> T-4322: Milestone m4 of T-4234 (PROGRAMME 3 Foresight: the user never has to say it): Built means used, done means seen. Outcome: a check lists every shipped capability with no caller on the default path, and a task whose result the user would look for is done only when it shows on the real surface
> T-5233: Child c4 of T-4321 (Predict, probe, act, score): The ahead-wake Stop hook runs ahead.wake beside wait-timer
## Interpretation
Reading 1: do T-4234, T-4319, T-4320, T-4321, T-4322, T-5233 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6731. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4234: avoidable steers per day fall week over week on the steer meter — verify with `sampo steers --json`
- [ ] T-4319: avoidable steers per day fall week over week on the steer meter — verify with `sampo steers --json`
- [ ] T-4319: sampo measure avoidable-steers gives avoidable steer rows per day from the steer meter over --window days, avoidable-steers-change gives that figure minus the window before, and a measure holds --max and --min in its own unit — verify with `python3 plugin/tests/run.py test_measure_steers test_measure`
- [ ] T-4319: every concern hold is booked in the project ledger and scored an hour on as acted, ignored or false, and an open concern no hold named is counted unheld — verify with `python3 plugin/tests/run.py test_holdscore`
- [ ] T-4319: the hold gauge is read: sampo measure false-holds and ignored-holds answer from the scored holds, and sampo status prints one Holds line for the week — verify with `python3 plugin/tests/run.py test_holds_measure`
- [ ] T-4320: a stalled lane, blocked work, a builder stuck in one call and a wait past 1.5 times its typical length are each noticed and acted on within minutes, on any box (T-3303, T-4226, T-4195)
- [ ] T-4320: a session idle on its builders alone is woken within minutes when a builder lane stalls or a builder call hangs, with the task or agent, the cause and its one recovery, on a box with no display and no systemd timer
- [ ] T-4320: a blocked task whose last open dependency closes is freed by the next Stop sweep (within ten minutes), not up to an hour later, and an unchanged block keeps the hourly cadence
- [ ] T-4320: an idle session waiting on a background job is woken once the job runs past 1.5 times its own measured typical time (its command or kind, from the ledger), and the line states elapsed against typical
- [ ] T-4320: sampo task wait states each still-running evidence run as elapsed against its typical, and past 1.5 times says so with what to do
- [ ] T-4321: before each stop Sampo predicts the user's next steer, runs its probe, acts on a hit and scores the prediction against what the user then says (T-4185)
- [ ] T-4321: a confirmed hit predicted at a session's last stop wakes that idle session once, before the user types; never with the drive off, paused, a muted class, a user message after the reply or a row already acted on — verify with `python3 plugin/tests/run.py test_ahead_wake`
- [ ] T-4321: a prediction whose own session stays silent is scored against the user's next message in another session of the project, so most predictions reach an outcome — verify with `python3 plugin/tests/run.py test_ahead_elsewhere`
- [ ] T-4321: sampo measure reads the foresight numbers: foresight-acted, foresight-right and foresight-scored, each a share over --window days that exits 1 under --min — verify with `python3 plugin/tests/run.py test_measure_foresight`
- [ ] T-4322: a check lists every shipped capability with no caller on the default path, and a task whose result the user would look for is done only when it shows on the real surface
- [ ] T-4322: sampo wired lists every public function no verb or hook reaches (T-5016) and every verb that no hook, rule, skill, agent, slash command, monitor, night job or reached code names, as file:line rows
- [ ] T-4322: a task whose diff adds a public function or verb that sampo wired lists cannot close until it is called on the default path or its log says why (unwired waived)
- [ ] T-4322: the census runs each night without anyone asking: unwired and never-used capabilities become captures (at most 10 a night, never the same title twice) and doctor warns when the unwired count grew
- [ ] T-4322: a task whose scope or edits touch a terminal surface (a TUI screen, the pane mod hooks, a statusline) closes only with a green run after its last edit that renders it
- [ ] T-4322: a task whose scope or edits touch a module that renders a page the user opens (the live page, the Board, the artifact page, the site build) or a path in the project meta surface_paths closes only with a fresh surface run
- [ ] T-5233: hooks.json lists hooks/ahead-wake as a second asyncRewake Stop hook after wait-timer, exec form with empty args and a timeout above WAKE_S, and test_docs' waker rule names both; the script exits 0 at once on an empty or broken payload or any error, exits 2 with the lead on stderr for a seeded confirmed do row of its turn, and a newer Stop's wake of the same session ends the older one — verify with `python3 plugin/tests/run.py test_ahead_wake test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-4234: the stop hold lands (T-4202)  <- CURRENT
2. [ ] T-4234: predict, probe, act, score (T-4185)
3. [ ] T-4234: a repeat means a wrong cause model (T-4189); T-4191 to T-4193
4. [ ] T-4234: stalls, blocked work and stuck builders noticed and acted on (T-3303, T-4226)
5. [ ] T-4234: built means used: every capability has a default-path caller
6. [ ] T-4319: write the full plan: sampo big plan T-4319, then sampo big check T-4319
7. [ ] T-4320: write the full plan: sampo big plan T-4320, then sampo big check T-4320
8. [ ] T-4321: write the full plan: sampo big plan T-4321, then sampo big check T-4321
9. [ ] T-4322: write the full plan: sampo big plan T-4322, then sampo big check T-4322
10. [ ] T-5233: red tests: the script on a broken payload exits 0 quickly; on a seeded project with a short wait it exits 2 with the lead; two Stops of one session leave one wake running; the test_docs waker rule counts wait-timer and ahead-wake by name
11. [ ] T-5233: plugin/hooks/ahead-wake built as wait-timer is (any error exits 0, SIGTERM exits 0, one pid file per session), the hooks.json entry, the test_docs waker rule, a row in docs/map/files-1.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:50:48Z created
## Follow-ups captured
