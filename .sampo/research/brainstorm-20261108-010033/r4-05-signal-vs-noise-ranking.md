# Brainstorm — lens: signal-vs-noise ranking

- **Subtract what the repo already tells you** — FEATURE — value 5 — effort M — risk low — category: dedupe
  Why: the pack's ideas dedupe findings against other branches and PRs, not against the repo's own CI logs, lint output, `TODO/FIXME/known` comments and open issues. A finding the maintainers already see is noise.
  Done when: on a fixture repo with a failing lint rule, a CI log and a `# known issue` comment, scout lists those findings as "already known" and ranks them below 0 new ones. A planted unknown bug still ranks first.

- **Rescan a null-transformed copy to measure the noise floor** — FEATURE — value 4 — effort M — risk low — category: noise measurement
  Why: assumption: detectors that depend on formatting, names or line numbers are fragile. A scan of a behaviour-preserving copy (reformatted, symbols renamed, in a temp worktree) should find nothing new and lose nothing real.
  Done when: `sampo scout --null-scan` reports per-detector flip rates on a fixture repo. A planted whitespace-sensitive detector is flagged fragile and demoted to advisory.

- **Schedule the prover by value of information** — PERFORMANCE — value 4 — effort M — risk med — category: proof budget
  Why: the pack ranks by value over cost-to-prove, but proof time is the scarce resource. Assumption: one proof attempt on a 50/50 finding teaches more than a fourth confirmation of a 95% one.
  Done when: on 20 planted findings with a fixed proof budget, the VOI order reaches the same number of proven true positives in at most 70% of the proof attempts that rank-by-value order needs.

- **Mine contradictions between detectors and file them against the detector** — FEATURE — value 4 — effort M — risk low — category: detector health
  Why: the pack covers per-detector precision and unique-catch counts, but not two detectors that disagree on the same span, such as "dead code" against "reachable and buggy". That is a detector bug, not a repo bug.
  Done when: a fixture where two detectors disagree produces one `detector-conflict` item naming both and no repo-level finding.

- **Weight classes by the repo's revealed priorities** — FEATURE — value 4 — effort M — risk low — category: ranking weights
  Why: the pack learns what a repo declines, but not what it acts on fastest. Issue labels, time-to-close and which fix commits get follow-up show whether this repo cares about security, perf or docs.
  Done when: on a fixture history where security issues close in 1 day and docs in 90, a security finding outranks an identical-score docs finding, and the one-line "why" cites the median close times.

- **Price findings in seconds of reading and rank against an attention budget** — FEATURE — value 3 — effort S — risk low — category: attention
  Why: caps by acted-on rate exist, but a short, proven finding costs the user far less than a long speculative one. Assumption: the user's real limit is minutes per day, not item count.
  Done when: with a 120-second daily budget the surfaced set sums to at most 120 estimated reading seconds, and each item shows its estimate.

- **Show rank as a band with honest ties** — CLEAN — value 3 — effort S — risk low — category: presentation
  Why: the pack has rank-stability gates and metamorphic tests, which imply scores are noisy. A hard "#3 vs #4" over-claims.
  Done when: bootstrapped scores that overlap render as one tied tier ("2–4"), and reruns with jittered inputs change the band label in under 5% of cases on the planted repo.

- **Print "what would promote this" on every unproven finding** — FEATURE — value 4 — effort S — risk low — category: explainability
  Why: "why this ranks here" exists, but the cheapest missing evidence ("needs a repro", "needs a reachable caller") turns a weak rank into a to-do for the prover.
  Done when: every item below the proof tier carries a `promote-if:` line. Satisfying it in a fixture moves the item up a tier.

- **Surface findings at the file being edited and stay quiet elsewhere** — FEATURE — value 4 — effort M — risk low — category: just-in-time
  Why: lessons are injected at the edit site, but findings only go to lists. Assumption: a finding in the file you just opened is read, and the same finding on a board is skipped.
  Done when: a hook emits at most one finding, under 300 characters, when a file with an open proven finding is edited. It emits nothing for files without one, within the hook p95 budget.

- **Discount findings in code that is about to be rewritten** — FEATURE — value 3 — effort M — risk low — category: temporal
  Why: the pack discounts findings fixed on other branches, not code about to be replaced. Open branches touching the file, deprecation markers and historical churn can all predict a rewrite.
  Done when: a finding in a file that an open branch deletes is demoted, with a reason, and returns when that branch closes.

- **Run decoy findings through the refutation pass** — SECURITY — value 4 — effort S — risk low — category: gate testing — wild
  Why: the refutation pass is a gate on unattended fixes. A gate that's never fed known-false items can't show it works.
  Done when: nightly, 5 synthetic false findings are queued ahead of real ones and the pass kills at least 4. A miss files a task against the pass.

- **Collect day-one labels by scanning old commits** — FEATURE — value 4 — effort M — risk med — category: calibration — wild
  Why: the pack backtests on FIX history. Scanning commit N-200 and checking which findings humans fixed by HEAD gives free positives. Findings still open after 200 commits are weak negatives, with no user clicks needed.
  Done when: on a repo with 500 commits, `sampo scout --retro` yields per-detector precision estimates that the planted-defect answer key confirms within ±15 points.

- **Calibrate with 10 pairwise duels at onboarding** — FEATURE — value 3 — effort S — risk low — category: elicitation — wild
  Why: typed dismissals need many events, but "which of these two would you fix first?" gives repo-specific weights from about 10 answers (Bradley-Terry fit). Assumption: users answer duels faster than they write rules.
  Done when: 10 duel answers change class weights, and the reordered top 5 matches a held-out set of the user's picks better than the default order.

- **Cut the Nth same-class finding by diminishing returns** — FEATURE — value 3 — effort S — risk low — category: novelty
  Why: the pack diversifies the top 5 across areas. A run with 40 hits from one class buries everything else even when collapsed.
  Done when: scores decay geometrically per class within a run, and a 40-hit class takes at most 2 of the top 10 slots.

Next question: What does the user actually do with the top 5 findings in the first week, and does the pack have a place that records a finding as "read and ignored" instead of "dismissed"?
Next question: Which of the above need a per-repo cost ceiling because a null-scan, retro-scan or decoy run could itself become the runaway the initiative is meant to avoid?
