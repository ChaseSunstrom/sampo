# Brainstorm — lens: learning from Sampo's own ledger

- **Turn every reviewed lane into a DPO pair: first draft rejected, accepted diff chosen** — FEATURE — value 5 — effort M — risk med — category: training data
  Why: each lane that had a fix round (p90 of 14) holds the same task twice: the draft that was refused and the diff that was accepted. Those are preference pairs on this repo with no labelling cost. Earlier ideas train a verifier or do RL; DPO teaches the generator directly and is cheaper on the LAN box. Assumption: the ledger keeps the first-draft SHA.
  Done when: `sampo ledger pairs --dpo` emits more than 500 redacted pairs, and a held-out pair set shows the LoRA'd 27B prefers the chosen side more than 70% of the time.

- **Label escaped bugs with SZZ blame-tracing** — FEATURE — value 5 — effort M — risk low — category: labels
  Why: today "accepted" counts as success even when a later task fixes a bug it introduced. SZZ blame-traces each fix commit's deleted lines back to the commit that introduced them, which gives "landed but escaped" labels. Every verifier idea above learns from labels that are optimistic without these.
  Done when: each landed task row carries `escaped_by: [T-…]` or none, and a spot-check of 30 rows by hand agrees on 25 or more.

- **Attribute each review finding to the hunk, turn and brief line that caused it** — FEATURE — value 4 — effort M — risk med — category: credit assignment
  Why: outcome labels are per lane, but the useful signal is per step, i.e. a process reward. Joining finding → hunk → the builder turn that wrote it → the brief clause it served shows whether briefs, localisation or edits fail.
  Done when: 80% of findings in the last 7 days link to a turn ID, and `sampo ledger blame` prints a breakdown by cause.

- **Clean the ledger's labels before anything learns from them** — FIX — value 4 — effort S — risk low — category: data quality
  Why: 381 reports read as no_report or uncommitted, and the throughput alarm mixes landed and never-landed lanes (T-8885). A verifier trained on those labels learns noise. A label audit should flag, quarantine or relabel rows: dead builder, killed run, infra red, user-dropped.
  Done when: `sampo ledger audit` reports a noise rate per label class, and training exports exclude quarantined rows by default.

- **Weight user corrections and drops as gold labels** — FEATURE — value 5 — effort S — risk low — category: user value
  Why: "What earlier brainstorms missed" lists asks the user had to make themselves (T-8882 to T-8885). Each steer, drop or "why hasn't X…" message is the most expensive failure signal Sampo has. Each one should become an exam case and a ranked lesson automatically.
  Done when: every new steer produces an exam scenario within one run, and the scorecard has a "user-had-to-ask" row that trends down.

- **Compile recurring fix diffs into deterministic ast-grep/semgrep rules** — PERFORMANCE — value 4 — effort M — risk low — category: zero-token checks
  Why: Haiku pre-checks still cost tokens. Fix-round diffs that cluster by normalised shape (an earlier open question) can become static rules that run in milliseconds at no model cost. One example is the SAMPO_ env guard missing a concatenated read (T-6650).
  Done when: there are 10 or more mined rules, and each catches at least one historical finding when replayed with fewer than 5% false hits on trunk.

- **Run a contextual bandit over brief templates and routing, rewarded by cost per landed task** — FEATURE — value 4 — effort M — risk med — category: self-tuning
  Why: "small-model mode" was a one-off A/B with no gain. A bandit keeps testing small brief and route variants continuously on live traffic, with the ledger as the reward, and kills the losers automatically.
  Done when: the bandit has run for 2 weeks, and its chosen arm's first-pass rate is at least the static baseline at the same or lower cost (with a confidence interval shown).

- **Prune review lenses by ledger yield per file kind** — PERFORMANCE — value 3 — effort S — risk med — category: cost
  Why: five lenses on every review costs the same whether a lens ever finds anything or not. Some lenses never produce a finding that survives, for example on docs or tests. Skipping a lens where its yield is zero cuts review cost without losing catches.
  Done when: review tokens per lane fall 20% or more, and the escaped-bug rate (from SZZ labels) is unchanged over 2 weeks.

- **Put every learned artifact on a champion/challenger with a temporal holdout** — CLEAN — value 4 — effort M — risk low — category: reliability
  Why: lessons, verifiers, rules and LoRAs will drift as the repo changes. Without a time-split holdout, a stale verifier keeps silently picking winners. Each artifact needs a holdout of last week's lanes and automatic demotion when it degrades.
  Done when: `sampo learned status` lists each artifact with its precision on the holdout, and a planted degraded verifier is demoted within one night.

- **Add a "What Sampo learned this week" page to the web UI** — FEATURE — value 4 — effort M — risk low — category: ui / observability
  Why: ui and observability are thin. The user has no view into whether the learning works. The page would show new rules, demoted lessons, a first-pass trend, fix rounds avoided, and the cost per landed task.
  Done when: the page renders from ledger data with empty, loading and error states, and each item links to the lane that taught it.

- **Learn the user's build/skip taste from checklist marks** — FEATURE — value 4 — effort S — risk low — category: simplicity
  Why: Pillar 3 shows every idea on a checklist with build/skip marks, and those marks are labels. A small ranker on the 27B can sort the next brainstorm by predicted "build" and fold near-duplicates. The list of ideas here already has more than 100 repeats.
  Done when: the predicted top 20 contains 15 or more of the ideas the user actually builds.

- **Wild: replay the project's whole history as an intelligence curve** — FEATURE — value 4 — effort L — risk low — category: measurement
  Why: wild. Re-run a fixed sample of 200 past tasks, from post-cutoff commits only, with each week's Sampo, local plus Haiku, on the LAN box at night. The output is one monotone chart of "would have landed first time" over Sampo versions, and it is the honest proof of "smarter than frontier".
  Done when: a weekly chart point is produced at no Claude cost, and a regression drops the curve visibly.

- **Wild: federate ledgers across repos by sharing rules and LoRA deltas, never code** — FEATURE — value 3 — effort L — risk high — category: privacy / network
  Why: wild. One repo's ledger is small. Sharing only compiled rules and adapter deltas, opt-in and redacted, lets every Sampo install learn from many repos while the code stays local.
  Done when: two repos exchange deltas, each one's first-pass rate rises on its own holdout, and a canary secret in either corpus never appears in the export.

- **Wild: Sampo writes its own brief critique before each build, trained on lanes where briefs failed** — FEATURE — value 4 — effort M — risk med — category: brief quality
  Why: wild. Credit assignment will show which brief clauses cause findings. A 27B "brief red-team" trained on those can flag vague done-whens at intake, off the critical path, while the task is queued.
  Done when: tasks whose flagged briefs were revised show 30% fewer change rounds than tasks whose flagged briefs were left as written.

Next question: What fraction of ledger rows has both the first-draft SHA and the accepted SHA for the same task? That caps how many DPO pairs and attribution links exist.
Next question: How often does a landed commit later get blamed by a fix? That is the true escaped-bug rate every "first pass" metric currently ignores.
