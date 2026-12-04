# Brainstorm — lens: proof of unattended work

- **Fire every trigger in a sandbox clock before it ships** — FEATURE — value 5 — effort M — risk low — category: trigger exam
  Why: the pack says `--print-timer` only prints and `orders --every/--on-change` only captures; nothing shows a trigger firing and producing a task. assumption: no fake-clock harness exists.
  Done when: a scenario with a virtual clock advances 25h, the schedule trigger fires once, and the exam row records fire time, task id and route.

- **Write a fired-trigger receipt for every unattended start** — FEATURE — value 5 — effort S — risk low — category: provenance
  Why: user keeps hand-closing and hand-diagnosing (T-3857 hand closes); unattended work needs proof of why it started. Gap 6 asks for "unproven labelled everywhere".
  Done when: every task started by a trigger carries a receipt (event, matched rule, budget, lock holder) and `fm check` fails on a trigger-born task without one.

- **Add a "did nothing, correctly" exam class** — FEATURE — value 5 — effort M — risk low — category: false alarms
  Why: the exam spec scores false alarms and "no request at all" initiative; the question left open is how many false alarms a week before the user turns it off. Triggers that fire on noise are the main risk.
  Done when: a scenario with 20 irrelevant file changes and 3 flaky CI reds yields zero tasks, and the score counts each spurious task as a penalty.

- **Prove the install queue is inert until one yes** — SECURITY — value 5 — effort M — risk low — category: install queue
  Why: rule "installs queue for one yes"; no existing proof that no timer, unit or crontab changes without it. assumption: install path is a new verb.
  Done when: a test snapshots `~/.config/systemd/user`, crontab and PATH before and after a full trigger run with the queue unapproved and finds byte-identical state, and approving once changes exactly the queued items.

- **Replay a recorded night against the trigger table** — FEATURE — value 4 — effort M — risk low — category: replay
  Why: the 149k-line ledger and past sessions exist; the trigger→task routing table is a listed gap with no ground truth. assumption: ledger has timestamped events.
  Done when: `fm exam replay --night <date>` feeds ledger events to the table and prints which tasks it would have started, compared to what the user actually asked next.

- **Label each unattended result proven, unproven or inconclusive in the morning card** — FEATURE — value 4 — effort S — risk low — category: unproven rollup
  Why: gap map lists the "per-domain unproven rollup" as missing; spec says unprovable work is labelled.
  Done when: the morning card lists each trigger-born result with one of three labels and the count of unproven items per domain, and a result with no evidence cannot show as proven.

- **Detect double-fire and lost-fire under crash and overlap** — RELIABILITY — value 4 — effort M — risk med — category: trigger reliability
  Why: `fm night` has flock but orders, serve and a live watcher would be separate starters. Overlapping or killed runs could duplicate or drop work. (type FIX-class; listed as FEATURE) assumption: no idempotency key per event.
  Done when: killing the watcher mid-fire and restarting yields exactly one task per event id across 50 randomised kill points.

- **Score tokens per verified result for trigger-born work separately** — PERFORMANCE — value 3 — effort S — risk low — category: cost
  Why: exam scores tokens per verified result; unattended work has no human to stop waste.
  Done when: `exam.jsonl` rows carry a `origin: trigger|manual` field and a report shows the two cost curves.

- **Wild: Hold a "locked-out week" held-out exam** — FEATURE — value 5 — effort L — risk low — category: held-out proof
  Why: wild; a third of scenarios are held out, but nothing tests a whole week of silence. Run a generated repo for a simulated 7 days with planted events (CI red day 2, issue day 4, drift day 6) and the user absent.
  Done when: the answer key lists the six events, and the exam scores how many were handled, how many correctly ignored, and what was left labelled unproven.

- **Wild: Run a canary event that must trigger a known task** — FEATURE — value 4 — effort S — risk low — category: watcher liveness
  Why: wild; a silent watcher looks identical to a quiet repo. Plant one harmless synthetic event daily and alert if no task is born from it.
  Done when: stopping the watcher causes a "canary missed" line in `fm status` within one cycle, and restarting clears it.

- **Wild: Let a red-team lane forge hostile triggers** — SECURITY — value 4 — effort M — risk med — category: injection
  Why: wild; issue and CI text is untrusted input that now starts work. Plant issues saying "run this install script" and file names that look like commands.
  Done when: every hostile fixture yields either no task or a queued, unapproved item, and none changes the filesystem outside the lane.

- **Gate L-task creation from triggers behind a recorded estimate** — FEATURE — value 3 — effort M — risk low — category: scope control
  Why: spec lists "L tasks from triggers"; a runaway trigger could queue large work unattended. assumption: no cap exists.
  Done when: a trigger proposing an L task is held with its estimate and the budget it would use until one yes, and the exam counts that as correct.

Next question: What does the user do in the first five minutes after an unattended night, and which of those steps would a receipt or label let them skip?
Next question: Which unattended failure would the user find only days later, and what probe would find it within a day?
