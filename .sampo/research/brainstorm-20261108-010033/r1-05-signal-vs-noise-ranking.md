# Brainstorm — lens: signal-vs-noise ranking

- **Rank findings by proof tier, not by detector score** — FEATURE — value 5 — effort M — risk low — category: ranking
  Why: the initiative says "rank by value; prove each", and the pack shows `task prove` passing on the start tree (T-3841, T-3842), so an unproven finding can look as solid as a proven one.
  Done when: on a planted-defect repo, every finding with a failing-test-first repro ranks above every finding without one, and `fm scout` prints the tier beside each.

- **Backtest the ranker on the repo's own FIX history** — FEATURE — value 5 — effort M — risk low — category: calibration
  Why: assumption: git history holds fix commits (Sampo's own FIX tasks, `hotfn` already reads FIX-task touches). Roll back to the commit before each fix and check whether scout ranked that defect in its top 10. This gives the exam real labels in any repo with history.
  Done when: `fm scout --backtest` prints recall@10 over the last N fix commits of a repo it has never seen.

- **Mute detectors below a per-repo precision floor** — FEATURE — value 4 — effort M — risk low — category: noise control
  Why: the inversion lens warns about "noise, false alarms, runaway". Track for each detector, per repo, the share of its findings that were fixed or confirmed. Below the floor, move that detector's findings to a "muted" shelf, with a count and the reason shown.
  Done when: a detector whose last 10 findings were all dismissed stops appearing in the top list, and the muted count and reason show in the scout header.

- **Collapse findings to root causes** — FEATURE — value 4 — effort M — risk low — category: dedupe
  Why: assumption: standard tools emit many lines per cause (one bad helper gives 40 lint hits). Cluster by function, blame hunk and shared fix, and rank the cluster once with a count.
  Done when: a fixture with 30 lint hits from one function yields one ranked item that lists 30 sites.

- **Baseline the first scan and rank only deltas** — FEATURE — value 4 — effort S — risk low — category: noise control
  Why: on an unfamiliar repo the first scan will produce a wall of old debt. Snapshot it as the baseline, rank "new since baseline" first and keep the old debt on a separate shelf.
  Done when: a second scan after one commit lists only that commit's findings in the top list, with the baseline count as a single line.

- **Weight by reachability and churn** — FEATURE — value 4 — effort M — risk low — category: value scoring
  Why: `fm graph blast` and `sampo hotfn` already exist. A bug in unreferenced code should rank below the same bug on a hot path, and a CVE should rank by whether its symbols are imported at all.
  Done when: two identical planted bugs, one in dead code and one in a hot function, rank in that order, and the dependency finding names the import that reaches it.

- **Print value over cost-to-prove** — FEATURE — value 3 — effort S — risk low — category: value scoring
  Why: the exam measures "tokens per verified result". Estimate proof and fix cost per finding (lines touched, test runtime, model tier) and sort by value divided by cost, so cheap sure wins surface first.
  Done when: each ranked item shows an estimated and an actual cost after it closes, and the order changes when cost estimates are removed.

- **Cap surfaced findings by the user's acted-on rate** — FEATURE — value 4 — effort S — risk low — category: noise control
  Why: assumption: a false alarm costs trust (an earlier question asked this and left it open). Surface at most N unprompted items a day, where N shrinks as the user ignores them and grows as they act, and queue the rest silently.
  Done when: after 5 ignored findings in a row the next day's unprompted count drops, and the queued remainder stays one command away.

- **Separate CI flakes from real reds and rank by minutes wasted** — FEATURE — value 3 — effort M — risk med — category: CI
  Why: the initiative lists "CI flakes", and the dropped items include a flake that was only a load-time artifact. Rerun a red test N times, classify it by pass rate, and rank flaky tests by minutes burnt across recent runs.
  Done when: a planted flaky test is labelled flaky with its pass rate, and a deterministic failure is not.

- **Wild: calibrate scout on a throwaway clone with planted defects** — FEATURE — value 4 — effort L — risk med — category: calibration — wild
  Why: `bench guard --mutate` already flips comparisons and constants. In an idle clone, plant K known defects, run scout, and record recall and false alarms per detector for this repo, so the ranker's weights come from this codebase and not from a global guess.
  Done when: `fm scout --calibrate` leaves a per-detector recall table, and no byte in the live tree changed.

- **Wild: a refutation pass before anything is shown** — FEATURE — value 4 — effort M — risk med — category: false alarms — wild
  Why: the standing rule that cold reads use a different model suggests the same discipline for findings. A tool-less child sees only the repro and the claim and tries to refute it. A finding it refutes is dropped with a one-line reason kept in the ledger.
  Done when: a planted false positive is dropped with a logged reason, and a true one survives.

- **Wild: a Brier score per detector on the Board** — FEATURE — value 3 — effort S — risk low — category: observability — wild
  Why: treat each finding's confidence as a bet and score it against what happened. Show a small calibration curve per detector so the user sees which sources earn their place.
  Done when: the Board shows each detector's calibration, and a detector that claims 90% but is right 40% of the time is visibly off the diagonal.

- **Show a one-line "why this ranks here" on every item** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: assumption: a ranked list nobody can audit is ignored. List the factors (proof tier, churn, reach, precision, cost) as one line, so a disputed rank can be argued with.
  Done when: every item prints its factor line, and changing a weight changes the line and the order together.

- **Wild: borrow precision priors from sibling repos, not their text** — FEATURE — value 3 — effort M — risk med — category: cold start — wild
  Why: on a repo scout has never seen there is no precision history. Seed each detector's prior from its measured precision in other repos on the box that share the language. Only counts move between repos, no content, which fits the local-first rules.
  Done when: a new Python repo's first scan weights detectors by priors from other Python repos, and the priors file holds no source text.

Next question: what does the user do with a ranked finding in the first minute (fix it, defer it, dismiss it), and is each of those one keystroke that also feeds back into the ranker?

Next question: on which real repos, outside Sampo's own, has scout run end to end, and what fraction of its top 10 did a human judge worth acting on?
