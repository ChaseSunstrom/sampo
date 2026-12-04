# Brainstorm — lens: signal-vs-noise ranking

- **Normalise each tool's scores per repo and cap any tool's share** — FEATURE — value 5 — effort M — risk low — category: ranking
  Why: assumption: scout will consume many tools' findings across languages (clippy, ruff, eslint, semgrep). A chatty linter would swamp the list, and no earlier idea normalises across tools. The direction is percentile-within-tool, so a tool that is noisy on this repo ranks lower than a quiet one.
  Done when: on a fixture repo where one linter emits 500 style findings and another emits 3 real ones, the top 10 contains at most 4 items from any one tool and includes all 3 real ones.

- **Demote generated, vendored and dead-zone code** — FIX — value 4 — effort S — risk low — category: noise filter
  Why: the map shows 9,243 files, mostly state directories. Generated and vendored trees are the same class of noise, and "reachability and churn" does not detect them. Signals to use: `linguist-generated` in `.gitattributes`, "DO NOT EDIT" headers, `vendor/`, `third_party/`, lockfile-adjacent output.
  Done when: planted defects inside a generated file, a vendored dir and a `node_modules` copy produce zero surfaced findings. The same defect in hand-written code is surfaced.

- **Suppress findings already fixed in another branch or open PR** — FEATURE — value 4 — effort M — risk low — category: dedupe
  Why: assumption: in any repo with open issues, scout's "real bug" is often already in flight. Re-verifying at HEAD only checks the default branch. The check is `git branch --contains`, the PR diff via `gh` if it is present, and a match on the touched hunk.
  Done when: a bug fixed on an unmerged branch is withheld with the line "in flight: branch X". The same bug with no such branch is surfaced.

- **Score exploit likelihood for dependency findings from an offline KEV/EPSS snapshot** — FEATURE — value 4 — effort M — risk low — category: dependencies
  Why: "reachable dependency rot" ranks by reachability, but severity alone still floods the list with high-CVSS, never-exploited advisories. A cached snapshot keeps it local and sends no repo data out.
  Done when: for a fixture manifest with 20 advisories, the known-exploited one ranks first and the snapshot's date prints beside the score. With the snapshot deleted, the run still completes and says the score is unavailable.

- **Link later FIX commits to earlier muted or dismissed findings** — FEATURE — value 5 — effort M — risk low — category: feedback loop
  Why: existing ideas mute noisy detectors and remember dismissals. Nothing measures when a suppression was wrong. A dismissal followed within N days by a fix commit touching the same function is a false-negative label, and the detector's mute threshold should be lowered.
  Done when: replaying a history where a dismissed finding was later fixed raises that detector's surface weight. A counter "suppressions later proven wrong" appears in the scorecard.

- **Audit the muted: surface a sampled 1 in 20 suppressed findings, labelled** — FEATURE — value 4 — effort S — risk low — category: noise filter
  Why: a filter that hides findings has no recall number unless some hidden items get shown. The user's reaction to the sample estimates what the filter is dropping.
  Done when: over 100 suppressions, 5 ± 2 appear in a "muted sample" block marked as such. Their keep/dismiss rate shows per detector.

- **Turn a hand-fix into a positive label** — FEATURE — value 4 — effort M — risk low — category: feedback loop
  Why: the existing "acted-on rate" counts only lane merges. When the user fixes a surfaced finding by hand, the finding's repro goes green on a non-lane commit. Without this label, the best-ranked findings look ignored and get demoted.
  Done when: a finding whose repro goes green after a manual commit is counted as acted-on, credited to that commit. The detector's precision rises accordingly.

- **Add initiative precision@k to `sampo scorecard`** — FEATURE — value 4 — effort S — risk low — category: measurement
  Why: the user asked for model-free scorecard measures where a bar missed for two ticks becomes a task. Initiative's signal-to-noise (proven-and-acted over surfaced, per detector and per repo) is a natural row.
  Done when: the scorecard prints the precision@5 and acted-on rate for scout. Two consecutive ticks below the bar file one task, and a third tick files no duplicate.

- **Rank by corroboration across independent detectors** — FEATURE — value 4 — effort M — risk med — category: ranking
  Why: assumption: one location flagged by a mutation survivor, a high-churn history, a past FIX touch and a lint is likelier real than any one alone. Plain summing double-counts correlated detectors, so use a noisy-OR with a per-pair independence discount learned from the precision ledger.
  Done when: on the planted-defect fixture, items with 3+ independent detectors have higher precision than items with 1. A test shows that two near-duplicate detectors count as one.

- **Route findings into page, ticket and log tiers** — FEATURE — value 4 — effort S — risk low — category: delivery
  Why: a top-N cut treats everything under the line the same. Tiering gives "interrupt now" (proven, high-blast, recent), "queue" (proven, ordinary) and "file only" (unproven). Only the first tier may notify.
  Done when: a fixture run puts exactly the proven high-blast item in tier 1 and sends no notification for tiers 2–3. The tier is printed with every item.

- **Compare two rankers by interleaving on the user's real picks** — FEATURE — value 3 — effort M — risk low — category: experimentation
  Why: "challenger scout in shadow" and "replay ranking weights against history" use synthetic or past data. Team-draft interleaving mixes two rankers' lists in one digest and credits whichever item the user acts on, giving a live comparison with no extra surface.
  Done when: after 30 acted-on or dismissed items, a report shows the win share of ranker A vs B with a confidence interval. Items never show duplicated.

- **wild — Treat decision latency as an implicit label** — FEATURE — value 3 — effort S — risk med — category: feedback loop
  Why: the user never labels findings, but how fast they dismiss is data. A dismissal in under three seconds means noise, and a long dwell followed by an action means signal. Store only the bucket, never keystrokes. Nobody asked for this.
  Done when: replayed timing logs shift a detector's weight in the expected direction. A setting turns it off, and nothing is recorded while it is off.

- **wild — Run a detector economy** — FEATURE — value 3 — effort M — risk med — category: ranking
  Why: every detector earns credit for each proven-and-acted finding and spends credit for each surfaced item. A broke detector stays in the free log tier until it earns back. This replaces hand-set precision floors with one self-balancing rule.
  Done when: a planted noisy detector goes broke after N false surfaces and stops appearing in tiers 1–2. A good detector's budget grows, and the balances print in `sampo scorecard`.

- **wild — Send a quiet-day receipt** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: when nothing clears the bar, silence is ambiguous: no news, or a broken scout. One line, "nothing cleared the bar; closest was X at proof tier 1; N detectors ran, M missing", makes absence informative and builds trust in the alarm budget.
  Done when: a clean-repo run emits exactly one line naming the runner-up and the detector counts. A scout that crashed emits a failure line instead and never the quiet-day one.

Next question: what share of the user's dismissals of scout findings were "true but not worth it" versus "false", and does any current label separate the two?
Next question: when the ranker is wrong, which costs the user more, a missed real bug or a wasted interruption, and has anyone measured both for one week of real traffic?
