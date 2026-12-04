# Brainstorm — lens: inversion: false and runaway triggers

**Earlier question I can answer:** the false-alarm cost is unknown, and it is the user's to set. Idea 1 makes it a number they set once and Sampo enforces. Their "dropped" items show what a false alarm costs them: a lane that sits left behind after a hand close, and a premise that turned out refuted.

- **Give triggers a weekly interruption budget** — FEATURE — value 5 — effort M — risk low — category: triggers
  Why: assumption: the user will turn off a noisy gauntlet or watcher, and the pack's false-alarm question has no number. Each trigger-born interruption (morning card line, blocked ask, grant request) spends from one user-set weekly budget. When it runs out, items fold into a single digest, and the trigger that spent the most is named.
  Done when: in a replayed week of 40 planted events with a budget of 5, exactly 5 interruptions surface, the rest appear in one digest, and the top spender is named.

- **Re-check the event's premise at fire time and at every step** — FEATURE — value 5 — effort M — risk low — category: false triggers
  Why: the "dropped" list shows premises that were already refuted when work started (T-1101, the green baseline). A CI-red or issue event can be stale by the time a lane starts (rerun green, issue closed, file reverted). The task re-reads the source and aborts with "premise gone" if it moved.
  Done when: an exam scenario that flips CI to green after the event fires but before the lane starts ends as "aborted: premise gone", with zero edits made.

- **Run a static amplification check on the trigger table** — SECURITY — value 4 — effort M — risk low — category: runaway
  Why: the existing loop guard and storm breaker act at runtime, and nothing proves the table itself is safe. A linter builds the graph (event → task type → events it can emit) and reports cycles and worst-case fan-out per event. The yes card shows that number before install.
  Done when: a table with a planted A→B→A cycle is refused at install, and a table with a 1→8→64 fan-out shows "worst case 64 tasks" on the yes card.

- **Make triggered work yield to a live session in the same worktree** — FIX — value 4 — effort S — risk low — category: collisions
  Why: assumption: `fm night` and orders are checked for CPU and budget, not for the user typing in the same repo. Before writing, a trigger-born task checks for an active session, dirty tree or held lane lock, and defers or moves to a fresh lane. The deferral is logged.
  Done when: with a dirty tree and an open session, a fired trigger creates no edits in that tree, and the deferral appears in the ledger.

- **Cap the sum of unattended spend across all triggers, with priority shedding** — FEATURE — value 4 — effort S — risk low — category: budget
  Why: the pack shows budgets for `fm night` only. Ten triggers that each stay under their own cap can still sum to a runaway. A global daily ceiling sheds the lowest-priority trigger first and says so on the morning card.
  Done when: with 10 triggers each at 30% of a daily cap, the 4th and later runs are shed in priority order and the card lists them.

- **Correlate events into one incident across sources** — FEATURE — value 4 — effort M — risk med — category: dedupe
  Why: a CI failure, an issue about it and a file change from the same fix are three sources that can create three tasks. Storm coalescing works per trigger, not across sources. Events are clustered by commit, path and error signature into one incident with one task.
  Done when: three planted events from different sources about the same failure produce exactly one task, with all three listed as its causes.

- **Allow one open ask per trigger** — FIX — value 3 — effort S — risk low — category: queue hygiene
  Why: a trigger blocked on a grant or question can re-fire and stack many identical blocked tasks (compare the 22 stuck "unmerged" lanes). While an ask is unanswered, later fires only update that one ask's evidence.
  Done when: 20 fires against one unanswered grant leave one open ask and one task, with a fire counter of 20.

- **Make the tier ceiling unable to ratchet** — SECURITY — value 4 — effort M — risk low — category: authority
  Why: the rules say "L tasks from triggers", and a trigger-born task could file follow-up tasks at a higher tier or with wider verbs. Each trigger's table row sets a ceiling that every descendant task inherits and cannot raise without a typed human yes.
  Done when: an exam task spawned by a tier-2 trigger that tries to file a tier-3 follow-up is refused and logged.

- **Add `fm trigger why-not <event>`** — FEATURE — value 3 — effort S — risk low — category: false negatives
  Why: the ideas list has "why did this start?" but nothing for the opposite, which silent non-firing leaves unexplained. It names the rule, filter, debounce or breaker that suppressed the event.
  Done when: a planted event suppressed by a debounce returns "suppressed by debounce 10m, rule R4", and an event with no matching rule returns "no rule".

- **Test the trigger layer for order and duplicate invariance** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: an exam built from fixed scenarios misses races. A metamorphic family duplicates events, shuffles their order and delays them. Outcomes must be the same set of tasks, and anything that cannot be checked is labelled unproven.
  Done when: for 20 generated streams, the shuffled, duplicated and original runs yield identical task sets, and the report lists any non-invariant trigger.

- **Wild: Add `fm unwind --since <time>`, one undo for everything done unattended** — FEATURE — value 5 — effort L — risk med — category: reversibility
  Why: assumption: the user wants to trust triggers only if a bad night costs one command. It uses the fired-trigger receipts to revert every unattended commit and lane, and reports what it could not undo, such as pushes.
  Done when: after a simulated night of 6 trigger-born tasks, one command restores the pre-night tree hash and lists the unrevertable items.
  wild.

- **Wild: Run a live honeypot project whose events must never fire a task** — SECURITY — value 3 — effort S — risk low — category: tripwire
  Why: assumption: the canary-event idea proves a known trigger fires, but nothing proves a wrongly broad trigger stays quiet in production. A decoy repo emits bait events (hostile issue, lookalike CI failure), and any task born from them raises an alarm.
  Done when: a deliberately over-broad rule fires on the bait, and the alarm names the rule within one tick.
  wild.

- **Wild: Have a cold child write each trigger's three worst nights before install** — FEATURE — value 4 — effort M — risk low — category: pre-mortem
  Why: the exam plants decoys by hand. Here a tool-less child reads only the trigger spec and writes three failure scenarios, and those become held-out exam cases for that trigger.
  Done when: each new trigger ships with three generated scenarios, and install is blocked if the trigger fails any of them.
  wild.

- **Wild: Add a "dead tired" mode that raises every trigger threshold after a bad streak** — FEATURE — value 3 — effort M — risk med — category: adaptive
  Why: assumption: false alarms cluster. After two refused or reverted trigger tasks, Sampo tightens its own thresholds and tells the user. The user's one yes is needed to loosen them again.
  Done when: after two planted reverts, the next borderline event is held for review, and the loosening is recorded with a grant.
  wild.

Next question: What is the maximum number of unattended tasks, per day and per trigger, that the user would accept before they would stop trusting self-triggering altogether?
Next question: Which trigger-born actions leave the machine (push, comment, issue reply), and does the exam treat any of them as reversible?
