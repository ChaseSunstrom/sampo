# Brainstorm — lens: user value

- **Sweep the deferred pile once, with kill probes** — FEATURE — value 5 — effort M — risk low — category: portfolio
  Why: about 30 "Later from T-07xx/T-08xx" tasks sit deferred, and the 325-item inbox is never thought about as a whole. A single exhaustive pass over the queue could merge, drop or promote items, each drop with a stated reason and a probe.
  Done when: `sampo think queue` outputs keep/merge/drop for every deferred task, each drop citing a probe that ran, and the open count falls with no task lost.

- **Detect one mechanism serving several asks** — FEATURE — value 5 — effort M — risk low — category: crossbreeding
  Why: T-3857, T-3858, T-3859 and T-3867 (skills, the library index, drafted skills, calling cards) probably share one index and one measurement. Crossbreeding currently happens only between approaches inside a single task. Assumption: the overlap is real.
  Done when: given those four briefs, a pass names the shared component and proposes one build order; a cold reader confirms no brief loses a requirement.

- **Enumerate the user-state matrix before any migration feature** — FEATURE — value 5 — effort S — risk low — category: reliability
  Why: T-3874 (`sampo update`) must cope with dev checkouts, release installs, the old `foreman` name and the shim plugins. Other states include a dirty tree, no `claude` on PATH, and a session started before the update. The spec lists some of these, but nothing forces completeness.
  Done when: the brief carries a state table, each row has a test or an explicit n/a, and a planted missing state (e.g. a session older than the update) fails the check.

- **Turn a blocked item into one question for the user** — FEATURE — value 4 — effort S — risk low — category: unblocking
  Why: T-0325, T-0335 and T-0336 stay blocked for months, though a thinking pass could reduce each to a single yes/no with a default.
  Done when: each blocked task shows a one-line question, a default and the cost of waiting, and answering it takes one command.

- **Audit the missed angle after every hand-work day** — FEATURE — value 4 — effort M — risk low — category: learning
  Why: on 2026-11-08 the user hand-closed merged tasks and hand-triaged the train, and those became T-3857 and T-3867. A step that asks "which angle, thought of earlier, would have prevented this?" could predict such asks.
  Done when: for a day with hand closes, the audit lists at least one missed angle per hand step and files a scenario; replayed on the 11-08 data, it names the close-prep and train-triage skills.

- **Show the changed-mind line only when depth changed the answer** — FEATURE — value 4 — effort S — risk low — category: legibility
  Why: the user dislikes noise and ritual receipts. A depth receipt on every close is itself ritual; it earns its place only when the first plan and the final plan differ.
  Done when: a close prints "depth changed X to Y because Z" in one line, and prints nothing when the first instinct held.

- **Price depth per user-visible outcome, not per token** — PERFORMANCE — value 4 — effort M — risk med — category: cost
  Why: the user keeps measuring cache reads and tokens. Depth should be judged as dollars per avoided reopen, per tier, in `sampo scorecard`.
  Done when: the scorecard shows, per tier, depth spend and reopen rate over the last 30 days, and an S tier with spend but no reopens drops one depth level.

- **Let Kalevala session steps carry a thinking floor that the tower cannot lower** — SECURITY — value 3 — effort S — risk med — category: unattended
  Why: T-3843 runs capped headless sessions that cannot ask anyone. An unattended seed or brief has no user to correct a first-instinct error, so skipping depth costs more there.
  Done when: a session step whose Approach section is below the floor is refused at filing, and the floor setting is not writable by an agent session.

- **Wild: Hold a Monday memo, a week of idle-budget thinking** — FEATURE — value 4 — effort L — risk med — category: initiative
  Why: assumption: the spare weekly budget can fund think-only passes on the three most-asked-about open decisions, delivered as a memo of the readings, the killed options and a recommendation.
  Done when: a Monday card lists three decisions, each with a recommended pick and its killed alternatives, built without user prompting and within a set cap.

- **Wild: Post premise bounties for idle agents to falsify** — FEATURE — value 3 — effort L — risk med — category: falsification
  Why: the cheapest way to avoid wrong work is to break the premise early. Premises could be posted as small, capped jobs claimed by idle lanes or local models.
  Done when: a posted premise gets a verdict (holds, broken, undecidable) with a command's output attached, before the task is picked up.

- **Wild: Regret futures — the agent's predicted reopen date** — FEATURE — value 3 — effort M — risk low — category: calibration
  Why: at close, the agent records "I expect this to reopen by D with probability p". The reopen data then grades its calibration and sets depth, replacing guessed thresholds.
  Done when: 30 closes later, a calibration plot exists and tiers with systematic overconfidence get deeper default thinking.

- **Wild: Offer a "plain vs deep" duel on one real task a week** — FEATURE — value 3 — effort M — risk low — category: trust
  Why: the user wants proof that Sampo beats plain Claude (T-1231, T-0866) and has no real corpus yet. One real task run both ways per week builds it from live work.
  Done when: each week one task's two outcomes are compared and stored, and the scorecard cites the running count.

- **Refuse thinking scaffolding on tasks with one obvious reading** — CLEAN — value 3 — effort S — risk low — category: simplicity
  Why: the request asks for exhaustiveness, and the user also pushes for lean context. An S task with a single reading and tiny blast radius must pay nothing.
  Done when: an S scenario with one reading uses no extra tokens compared with the current baseline, while an ambiguous one still lists its readings.

Next question: which of the user's last 20 corrections were a wrong reading, and which were a wrong approach, since they need different fixes?
Next question: does the user read the memo, card or receipt at all, and which of them gets acted on in practice?
