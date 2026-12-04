# Brainstorm — lens: blind spots

- **Inventory every transcript line type and render it in the mod's style, or record why the host forbids it** — FIX — value 5 — effort M — risk low — category: terminal rendering
  Why: The user reports that "ran 3 stop hooks" and "a few other things" look unlike the mod text. Missed question: "which visible surfaces do we not render, and how would we know?" Assumption: the mod API can override some host lines but not all.
  Done when: A fixture transcript covering hook summaries, collapsed tool groups, errors, permission prompts, compaction, interrupts and background notices renders each as styled or listed unsupported with its reason.

- **Fail the gate when a new Claude Code release shows an unclassified line type** — FEATURE — value 4 — effort M — risk low — category: drift detection
  Why: Assumption: host updates add or reword lines, so a one-time restyle will decay. The user should not be the detector.
  Done when: A fixture with one unknown message kind turns the UI check red and names it.

- **Give every non-terminal lane state an owner, a next action and a deadline** — FIX — value 5 — effort M — risk med — category: lane liveness
  Why: T-6966, T-5746 and T-6426 are all work stuck with nobody due to move it. Missed question: "which states have no exit?" Minimum fresh-session schema: base, tip, verdict at tip, owner, next action, expiry; verdicts signed by the session of record.
  Done when: A generated test walks every state with its lead dead and finds an automatic exit or a named user-only blocker.

- **Run the suite under injected load, frozen clocks and shuffled order** — FIX — value 4 — effort M — risk low — category: flakiness
  Why: T-6952 ordered asks by capture second, and trunk also went red after a train. Missed question: "what else assumes time, order or an idle machine?"
  Done when: A planted same-second ordering test is caught before landing.

- **Ledger the cause of each review round and red trunk** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: Carried questions on drift, stale state and preventable findings can't be answered from the pack. Tag each round: lens-preventable, cross-file, stale base, conflict, flake or design.
  Done when: A report gives each cause's share over the last 100 landed lanes, with unknowns counted.

- **Track every landing through to what the user actually runs** — FEATURE — value 5 — effort M — risk med — category: delivery
  Why: T-7052 needed a manual ask to publish. Missed question: "where can finished work sit unseen?" Check pushed, public, plugin version bumped, installed, services restarted and site updated, within existing grants.
  Done when: A landed change absent from the installed plugin shows on the Board with its stuck stage and age.

- **Prove each always-on piece survives reboot, OOM and logout** — FEATURE — value 4 — effort M — risk med — category: operations
  Why: T-7049, the lead keepalive and the idle tick were each requested separately. Missed question: "what only works because someone started it?"
  Done when: A drill kills each unit and every one recovers or alerts within 60 seconds.

- **Seed one fault per pipeline stage and time its detection** — FEATURE — value 4 — effort M — risk med — category: observability
  Why: T-7060 asked for knowledge within seconds. A sentinel is only trustworthy if its silence is tested. Assumption: drills can run in an isolated state directory.
  Done when: Each stage has a measured detection latency, and any undetected fault turns doctor red.

- **Route each internal model call by a visible local-versus-Claude parity table** — PERFORMANCE — value 4 — effort L — risk med — category: local models
  Why: T-5770, T-4105 and T-7026 moved chores one at a time. Missed question: "which calls still use Claude without evidence they must?" Use local runs and recorded outcomes only, per the 2026-11-26 benchmark rule.
  Done when: Every call site lists its model, local pass rate or "unmeasured", and fallback.

- **Extend the scanner to secrets, dependencies, SBOM and licences, each with verified fixes** — SECURITY — value 4 — effort L — risk med — category: scanning
  Why: T-6956 asked for a whole product category. Missed question: "which tool would the user expect built in?" Assumption: the truncated "Exists:" note leaves some of these uncovered.
  Done when: A seeded repo yields one finding per class, and each auto-fix passes its tests and a rescan.

- **Replay the user's past asks to grade brainstorms** — FEATURE — value 4 — effort M — risk low — category: foresight (wild)
  Why: wild. Hide later asks, brainstorm from the earlier snapshot, and score predictions. This turns the misses list into a measure, using local models.
  Done when: Each lens has a hit rate on held-out asks.

- **Spawn a phantom user that watches the real screen and files complaints** — FEATURE — value 5 — effort L — risk med — category: dogfooding (wild)
  Why: wild. The rendering complaint is visible only on screen. A local vision model reviews terminal and Board captures for inconsistency, staleness and stalls. Assumption: one is available.
  Done when: With the hook line left unstyled, it files that defect unprompted.

- **Forge hook runs into one living line** — FEATURE — value 3 — effort M — risk low — category: delight (wild)
  Why: wild. Replace "ran 3 stop hooks" noise with a small struck-metal line naming what each hook checked, heating while running, expandable on failure. Assumption: the host allows replacement and animation.
  Done when: Three hooks collapse to one themed line, and a failing hook stands out with its reason.

Next question: Which lines and states has the user seen only as screenshots or complaints, with no fixture that reproduces them?

Next question: For each automation, what independent signal would show it had silently stopped, and who receives it?
