# Brainstorm — lens: sci-fi

- **Compile the Approach section into an executable probe graph** — FEATURE — value 4 — effort M — risk med — category: thinking
  Why: the pack's ideas want kill reasons with real probes, but today the section is prose a lint can only pattern-match. The 2030 planner holds the tree as data and walks it. Today's slice is a small `think.json` of nodes (`claim`, `probe_cmd`, `kills_if`, `cost_s`) and a zero-model interpreter that runs them cheapest-first and marks each node alive, killed or "probe could not run".
  Done when: `sampo think run T-x` on a fixture with 4 approaches runs the probes, kills the two refuted ones, and writes the status back, with 0 model calls and a test.

- **Jail every probe in a read-only sandbox** — SECURITY — value 4 — effort M — risk low — category: ward
  Why: exhaustive thinking multiplies the commands an agent runs "just to check". Today a probe is an ordinary shell command. Slice: run `probe_cmd` under bubblewrap or landlock with a read-only bind of the tree, tmpfs scratch and no network. A probe that needs to write fails as "needs lane", not as a refutation.
  Done when: a probe that runs `touch src/x` or `curl` fails inside the jail, the repo is byte-identical afterwards, and the Ward corpus gets both cases.

- **Prune by dominance before spending a probe** — PERFORMANCE — value 3 — effort S — risk low — category: thinking
  Why: assumption: many approach lists include an option whose file set is a strict superset of another's with the same done-when. The 2030 planner prunes by structure first. Slice: use `fm graph blast` per approach and drop B when blast(A) ⊂ blast(B) and A isn't costlier, recording "dominated by A".
  Done when: a planted pair (small fix vs. same fix plus a refactor) drops the larger option with a dominance reason and no probe run.

- **Calibrate predicted blast radius against the real diff** — FEATURE — value 4 — effort M — risk low — category: depth calibration
  Why: tier (S/M/L) and depth are set from guessed blast radius, yet no record compares the guess to what the diff touched. Slice: store the predicted file set at plan time, compare it at close, and keep a per-area under-prediction rate that raises the depth floor where it runs high.
  Done when: closing a task prints "predicted 3 files, touched 7 (+4)"; after 10 closes `sampo scorecard` shows the per-area rate.

- **Seed the tree with a reopen-risk prior** — FEATURE — value 3 — effort M — risk med — category: prediction
  Why: the pack asks about tracing later FIXes back, but nothing predicts forward. Slice: from closed tasks, learn which features (area, approach class, tier, touched hot files) preceded a reopen or FIX-after-close, and show that prior beside each approach as a starting weight, never a veto.
  Done when: a backtest on closed tasks shows the prior ranks the later-reopened approach above median in more than 60% of cases, or the feature is reported as no better than chance.

- **Write architecture decision records from closed trees** — FEATURE — value 3 — effort S — risk low — category: docs
  Why: docs are listed as thin. Each closed tree already holds the choice, the killed options and the probes. Slice: emit a short `docs/decisions/T-x.md` (chosen, rejected with kill reason, what would reopen it), and have a session read the matching one before proposing in that area.
  Done when: closing an M task with a tree creates the file, and a planted re-proposal of a recorded kill is flagged with a link to it.

- **Give external children a claims-only brief** — SECURITY — value 3 — effort S — risk low — category: privacy
  Why: falsifier and cold-read children are fed the raw pack, including the user's pasted words and standing steers. Slice: a redactor builds a brief of claims, probes and file names only, and a child gets the verbatim words only if its role needs them.
  Done when: a falsifier child's recorded input for a planted secret and a planted private sentence contains neither, and its verdict is unchanged on the 9 held-out scenarios.

- **Add a zero-flag `sampo think next`** — FEATURE — value 3 — effort S — risk low — category: DX
  Why: simplicity is thin, and a user will not learn a flag per thinking feature. Slice: one verb that reads the current task's graph and prints the single cheapest unrun probe that splits the live approaches, running it on Enter.
  Done when: running it twice in a row on a 3-node graph runs two different probes and the third call prints "tree settled: A".

- **Wild: store the thought tree as git refs** — FEATURE — value 3 — effort M — risk med — category: thinking storage
  Why: wild. The tree becomes `refs/sampo/think/<task>/<node>` commits (claim as message, probe output as a note), so `git log --graph` is the viewer, any harness can read it, parent hashes expose hand-edited or corrupted nodes, and lanes inherit it by fork.
  Done when: `git log --graph --oneline refs/sampo/think/T-x/*` shows the tree for a fixture, and altering a parent node makes `sampo doctor` report a chain break.

- **Wild: ablate each standing steer to see which ones move the plan** — FEATURE — value 3 — effort M — risk med — category: lean thinking
  Why: wild. There are about 50 resident steers and nobody knows which change a plan. Overnight, re-plan 20 closed briefs with one steer withheld at a time and rank steers by plan change. Never-moving steers move out of the resident digest (kept recallable); strong ones are pinned.
  Done when: a report lists each steer's flip count over 20 briefs, with the zero-flip steers named and the guard-keyed ones excluded from removal.

- **Wild: choose the falsifier by its record of overturning this planner** — FEATURE — value 3 — effort M — risk med — category: agents
  Why: wild. A falsifier from the same family as the planner shares its blind spots. Keep a ledger of, per child model, how often its objection was later proven right, and route the next falsifier to the best, with one slot reserved for exploring others.
  Done when: after 30 falsifier runs the router prefers the model with the highest upheld-objection rate, and `sampo scorecard` shows the table.

- **Wild: export a portable thought capsule between harnesses** — FEATURE — value 3 — effort M — risk med — category: devices/agents
  Why: wild. Sampo drives Claude Code, Codex, Gemini and opencode, but the tree lives in one session's context. Slice: a hash-stamped JSON capsule of live nodes, kills and the last probe, loaded by any adapter at start so a switch of harness mid-task doesn't restart the thinking.
  Done when: a task planned under one adapter resumes under another with the same live approaches and no re-run of settled probes.

- **Add a probe-cost table measured per repo** — PERFORMANCE — value 2 — effort S — risk low — category: depth governor
  Why: assumption: the cheapest-first order uses guessed costs. Time each probe class (grep, blast, one test file, suite) on first use and keep a rolling median so the interpreter orders by seconds per split.
  Done when: the table lists measured seconds per probe class and a changed class cost reorders a fixture's run order.

Next question: Which of the Approach section's rejected options were later the shipped fix, and what probe would have separated them at plan time?
Next question: What does a thinking pass cost in cache-read tokens on a median M task today, measured rather than assumed?
