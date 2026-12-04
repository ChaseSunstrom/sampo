---
id: T-6789
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/map/files-lib-1.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, plugin/lib/sampo/ahead.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/foldpage.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/wired.py, plugin/tests/test_ahead_elsewhere.py, plugin/tests/test_ahead_wake.py, plugin/tests/test_capture_classified.py, plugin/tests/test_capture_placement.py, plugin/tests/test_fold_cli.py, plugin/tests/test_measure_fold.py, plugin/tests/test_measure_foresight.py, plugin/tests/test_wired_gate.py]
depends_on: [T-4246, T-4319, T-5005, T-5011, T-5016, T-5020, T-5021, T-5022, T-5026, T-5217, T-5229, T-5230, T-5236, T-5245, T-5246]
source: user
created: 2026-11-26T01:51:18Z
updated: 2026-11-26T01:51:18Z
asked: derived
batch: [T-5232, T-5234, T-5235, T-5238, T-5249, T-5250, T-5252, T-5255]
---
# Batch: ahead.wake: a foresight hit booked afte…; A prediction is scored against the next…; Foresight numbers in sampo m…
## Raw request
> T-5232: Child c1 of T-4321 (Predict, probe, act, score): ahead.wake: a foresight hit booked after the stop wakes that idle session once
> T-5234: Child c3 of T-4321 (Predict, probe, act, score): A prediction is scored against the next message in any session
> T-5235: Child c2 of T-4321 (Predict, probe, act, score): Foresight numbers in sampo measure, from ledger events that outlive the rows file
> T-5238: Child c2 of T-4322 (Built means used, done means seen): A close that adds an unwired function or verb is refused
> T-5249: Child wire-type of T-4324 (Placed at capture): Capture and intake take type and tier from the classifier; a typed type or tier stands
> T-5250: Child wire of T-4324 (Placed at capture): Capture writes the placement record on the reply, the brief and the event; a child verdict folds into its big task
> T-5252: Child f1 of T-4325 (The fold): Fold verb wiring: check, propose, accept and apply from the CLI; standalone means loose
> T-5255: Child f6 of T-4325 (The fold): Fold measures: standalone-open, fold-unfolded and fold-built-checked
## Interpretation
Reading 1: do T-5232, T-5234, T-5235, T-5238, T-5249, T-5250, T-5252, T-5255 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6789. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5232: ahead.wake(raw) on a Stop payload returns 2, prints the lead on stderr and books one woke acted event when a confirmed do row of that payload's turn is booked within WAKE_S, its probe still holds and its class is not muted; it returns 0 with no event for no row in time, a dropped, unchecked or invalid row, a muted class, the drive off, paused, headless, a reply that asks the user, a user message after the reply, a row whose claim another path took, or a session already continued or woken since the user's last message; it returns 0 without waiting when ahead.say names another turn; ahead.act claims a row once, so a hold and a wake racing on one row act once — verify with `python3 plugin/tests/run.py test_ahead_wake`
- [ ] T-5234: a row whose own session stayed silent ELSE_S after its reply is scored against the earliest message from another session of the project inside ELSE_S, its score event marked elsewhere; a row whose own session answered is scored there; with no message anywhere it closes stale as before; a woke row the user then says scores said_anyway; an elsewhere miss does not count toward muting its class (classes and the trim's tally) while an elsewhere hit does — verify with `python3 plugin/tests/run.py test_ahead_elsewhere`
- [ ] T-5235: each acted event and each score event also books one ledger event (ahead_acted, ahead_score, fields as the Design says); sampo measure foresight-acted, foresight-right and foresight-scored read those events over --window days, print the share and exit 1 under --min; events outside the window are left out; the window still reads after the rows file was trimmed; with no events they say so and exit 1 only under a bound — verify with `python3 plugin/tests/run.py test_measure_foresight`
- [ ] T-5238: finish and done refuse a task whose diff adds a public function or verb that wired lists, naming file:line and the waiver; it closes once a verb or hook reaches it or the log holds unwired waived, a waiver naming an open task leaves an open follow-up line on that task, and a task whose diff adds no def never scans — verify with `python3 plugin/tests/run.py test_wired_gate`
- [ ] T-5249: an untagged capture with a stub live backend takes its type and tier from capclass and the reply shows the backend and probability; a tagged one keeps its tag and a passed tier stands; the near-duplicate check reads the classified type; sampo intake tiers each item the same way; the intake-type and intake-tier shadow rows keep the rule answer as path — verify with `python3 plugin/tests/run.py test_capture_classified`
- [ ] T-5250: each capture reply (and its --json), one Placed line on the log of the new brief or target and data.placed on the capture event carry type, tier and where with backend, probability and reason; place_capture gets only the time the classifier left; a child verdict folds the capture into its big task and the reply names the big task and sampo big check; a refused fold files it as new with the refusal as reason; a merge or duplicate verdict keeps the capture as its own task and names the task it repeats — verify with `python3 plugin/tests/run.py test_capture_placement`
- [ ] T-5252: through the CLI, sampo fold check --n and --seed sample and --mark records ok and refuted, propose, accept and apply reach their modules or say not built yet, set_verdicts writes many rows at once naming each refusal, and a big task or a child is shown placed, never counted standalone or unfolded — verify with `python3 plugin/tests/run.py test_fold_cli test_fold_page test_fold_check`
- [ ] T-5255: sampo measure standalone-open, fold-unfolded and fold-built-checked print counts in tasks from the fold snapshot and exit 1 past --max or under --min; a placed task never counts; fold-unfolded counts only items made at or before the newest fold_propose event and names the newer ones; fold-built-checked counts ok and refuted marks; the lane measures still read minutes — verify with `python3 plugin/tests/run.py test_measure_fold test_measure`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-5232: red tests in plugin/tests/test_ahead_wake.py on a seeded say file, rows file, drive record and transcript, the wait set short by the environment, no model: each exit above, the woke event, one act per row under a race of two callers, one wake per user turn, and no wait for a turn the Stop hook handed no tick  <- CURRENT
2. [ ] T-5232: ahead.act takes an exclusive per-row claim and returns whether it acted; hooks._ahead_hold continues only on True (one line in plugin/lib/sampo/hooks.py); ahead.wake in plugin/lib/sampo/ahead.py with the cheap checks first, the turn recomputed as spawn_detached does, the wait up to WAKE_S or the tick's memo, the probe once more, ahead.user_waiting, precision_ok and the drive record; the fmahead row in docs/map/files-lib-1.md
3. [ ] T-5234: red tests on seeded steers.jsonl and ahead.jsonl with a fake local model: own session first, another session's message, none in the window, a woke row said anyway, ten elsewhere misses that leave a class unmuted
4. [ ] T-5234: _next_message falls back to another session's message once ELSE_S passed; score marks the event elsewhere and counts woke with continued and captured; classes and _fold skip elsewhere misses; the fmahead scoring row in docs/map/files-lib-1.md
5. [ ] T-5235: red tests on seeded ledger events and a rows file trimmed past ROWS_MAX: continued, woke, captured and stale acted events, scored hit, miss, prevented, said_anyway, stale and unread, and events older than the window
6. [ ] T-5235: the two c.log_event calls in ahead.act and ahead.score; register the three in MEASURES as project readers in the shape T-4319 c1 adds; the fmmeasure row in docs/map/files-lib-3.md
7. [ ] T-5238: write failing test_wired_gate on a temp project: unwired def refused, wired def closes, waived closes, a waiver naming an open task appends a follow-up that task close then needs settled, no added def means no scan
8. [ ] T-5238: wired.safe_gaps reads core.task_base and core.task_diff for added defs and add_parser verbs, then scan_full, failing open; call it beside concerns.safe_gaps in cli.py done() and finish
9. [ ] T-5249: plugin/lib/sampo/cli.py: cmd_capture calls capclass.classify right after the tag is read and before _near and _create; cmd_intake calls it per item for the tier; _shadow_intake writes the rule answer the classifier kept
10. [ ] T-5249: plugin/tests/test_capture_classified.py: untagged, tagged, passed tier, live stub, near check on the classified type, intake items, shadow path is the rule
11. [ ] T-5250: plugin/lib/sampo/cli.py: one placement record from the classifier and the place_capture verdict of T-5021, written to the reply, the log and the capture event; a child verdict folds through big.task_fold after the capture lock is released, its printed output kept out of the reply
12. [ ] T-5250: plugin/tests/test_capture_placement.py: record on reply, log, event and json; shared deadline; child fold; refused fold; merge and duplicate kept with the target named
13. [ ] T-5252: red tests through the CLI on a temp project: fold check --n 3 --seed 1, check --mark ID refuted turning the row to stays, a big planned task and a parented task left out of standalone and unfolded and shown as placed, set_verdicts with one bad row writing the good ones and naming the bad, propose and apply printing not built yet with the module hidden in process
14. [ ] T-5252: the parser flags and lazy dispatch in cli.py and foldpage.cmd_fold; set_verdicts with set_verdict as its one-row case; snapshot marks big and parented tasks placed; the fmfoldpage row in docs/map/files-lib-2.md
15. [ ] T-5255: red tests on a temp project with a seeded ledger: the three counts, both bounds, a big task and a child left out, a capture after the propose event, a refuted mark counted
16. [ ] T-5255: register the three as project readers in MEASURES; the measure help in cli.py names each unit; update the fmmeasure row in docs/map/files-lib-3.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:18Z created
## Follow-ups captured
