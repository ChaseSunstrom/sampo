# Brainstorm — lens: lead session turns: what the Opus lead still does by hand

- **Patch plan-gate refusals before they reach the lead** — FIX — value 5 — effort M — risk low — category: plan gate
  Why: 3-4 refused M-plan rounds come from missing confidence wording, Undo lines, and rival read; these fixes are deterministic.
  Done when: 10 consecutive M plans pass plan-gate with zero lead edits to plan text.

- **Let the lead sign accept, not write audit prose** — CLEAN — value 5 — effort M — risk low — category: accept ceremony
  Why: five audit texts per accept are still hand-written, while tests, guard verdicts, diff hash, and undo point are machine-derivable.
  Done when: 20 accepts emit one signed receipt and lead accept turns average under two tool calls.

- **Emit an executable safe rewrite for every guard denial** — SECURITY — value 5 — effort M — risk med — category: guard denial
  Why: the lead writes scripts to dodge false refusals, and a single-quoted awk `>` was misread as a state write.
  Done when: 7 days show zero hand-written guard-dodge scripts and every denial has a tested rewrite or auto-filed appeal.

- **Auto-resume parked lanes when their blocker clears** — FIX — value 5 — effort M — risk low — category: lane recovery
  Why: the lead re-queues parked lanes; five lanes waited for a 30-60 min land, and a finished resolver never starts the next.
  Done when: no lead requeue tool calls in 72h and each parked lane resumes within 10 min of blocker clear.

- **Generate flake verdicts by isolated replay** — FEATURE — value 5 — effort M — risk med — category: flake triage
  Why: one flaky class parked 16 lanes, and blame search parked every lane because the class was red in all subset trees.
  Done when: an injected shared-cache flake is classified flake, not lane fault, with zero lead tool calls.

- **Refuse conflict-marker commits and merge hot files by AST rule** — SECURITY — value 5 — effort M — risk med — category: conflict merge
  Why: 11+ lanes parked on cli.py, train.py, lanes.py, core.py, MASTER.md; one WIP merge committed conflict markers and turned 77 test classes red.
  Done when: any commit containing conflict markers is refused, and hot-file conflict parks are zero for 7 days.

- **Run disk care as a policy daemon with receipts** — FIX — value 4 — effort S — risk low — category: disk care
  Why: disk fell to 2.6 GB from cargo caches, and the lead still performs disk care manually.
  Done when: 7 days keep free disk above 5 GB with zero lead disk-care turns.

- **Recover rebooted lanes from durable launch receipts** — FIX — value 4 — effort M — risk low — category: reboot recovery
  Why: each reboot killed 19 lanes; recovery is one command, but every builder is relaunched by the lead, which re-reads its brief.
  Done when: after simulated reboot, all lanes resume without lead tool calls and without a full brief re-read.

- **Tag every lead chore turn with the missing command** — CLEAN — value 4 — effort M — risk low — category: lead telemetry
  Why: the lead still spends most turns on chores; a measured ledger is needed to know which hand turns remain and what command replaces them.
  Done when: `sampo doctor` lists every lead chore turn with its tool-call sequence and a suggested command.

- **Compile three repeated lead chores into tested commands** — FEATURE — value 5 — effort M — risk med — category: lead automation
  Why: wild — the user wants no hand commands, and the lead repeats manual chore turns; three repetitions should become a replayable `sampo chore`.
  Done when: 10 most-repeated lead chores generate commands that replay without lead intervention and pass tests.

- **Make the lead a judge-only terminal for chores** — FEATURE — value 4 — effort M — risk med — category: lead UI
  Why: wild — the lead writes audit prose, plan wording, requeues, and dodge scripts; it should approve/reject and route chore writing to a clerk.
  Done when: a 24h run shows zero lead write/edit tool calls for chores and every blocked prose attempt is auto-routed.

- **Leave a handwork tombstone for every manual lead turn** — CLEAN — value 3 — effort S — risk low — category: delight
  Why: wild — making hand turns visible as tombstones with estimated saved tokens turns a cost center into a visible product win.
  Done when: the statusline shows the last handwork tombstone and every manual chore has a saved-token estimate.

Next question: Which of these lead hand chores is highest-cost by tokens per occurrence: plan-gate wording repairs, five accept audit texts, re-queueing parked lanes, or flake diagnosis?
Next question: What is the smallest “lead-only judgment” class that must remain manual, so the judge-only terminal can safely forbid everything else?
