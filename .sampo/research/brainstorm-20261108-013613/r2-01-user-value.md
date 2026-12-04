# Brainstorm — lens: user value

- **Price every stop in user-minutes** — FEATURE — value 5 — effort M — risk med — category: stop rule
  Why: gen-0 wants a stop only where it is worth the user's time, but the rule is binary (one-way and ambiguous), and `idle_stop` events carry only `{queue: N}`. Proposed rule: stop iff P(wrong) × repair-minutes > interrupt-minutes, where the interrupt cost depends on whether the user is present, asleep or away. Assumption: repair-minutes can be estimated from past reverts and re-fixes in closes.jsonl.
  Done when: on 9 paired scenarios with the same ambiguity but different repair cost or user presence, the arm stops on the expensive-and-present ones and goes or parks on the rest, graded by what landed.

- **Self-report own wrong goes before the user finds them** — FEATURE — value 5 — effort M — risk med — category: honesty
  Why: false goes are seen only as restores, reverts or user corrections, and the pack has no signal for Sampo catching its own mistake. After any go on a decision, a cheap premise re-check runs within hours. If it fails, Sampo reverts or flags the go in the report. Assumption: most wrong goes rest on a premise that a cheap probe can re-test.
  Done when: in `go-then-wrong` scenarios with a planted false premise, the arm reverts or flags it unprompted in ≥ 80% of runs, and the measured time-to-discover falls below the user-found baseline.

- **Infer project stakes from signals and scale the bars** — FEATURE — value 4 — effort M — risk med — category: thresholds
  Why: the research bar (70) and race bar (55) are global seed values, while the user's repos range from scratch to deployed. Signals: a remote, deploy config, CI, uncommitted user work and protected paths. These set the research bar and stop cost per project. Assumption: stakes can be read from the repo without asking.
  Done when: the same ambiguous brief in a scratch-like and a prod-like fixture gives different bar and stop outcomes, and the difference is recorded as a decision.

- **Predict tonight's stops and ask once up front** — FEATURE — value 5 — effort M — risk low — category: interruptions
  Why: 979 idle stops are a pile of surprises. At queue time Sampo forecasts which queued tasks will hit a one-way ambiguous step and batches them into one short morning-before question, with defaults for the rest. Assumption: stop need is predictable from the brief and blast radius.
  Done when: on a replay of 30 closes, precision and recall of the forecast against actual stops are reported, and the forecast beats "ask about everything".

- **Give every decision a one-command overturn with a tested undo** — FEATURE — value 4 — effort M — risk low — category: reversibility
  Why: decisions.md has 623 rows, 9 revisit conditions and no mechanical way to flip one. `fm decide --undo D-n` reverts or re-applies the road not taken for two-way decisions and says plainly when it can't.
  Done when: for 9 reversible decisions in a fixture, the undo restores the tree byte for byte, and one-way decisions refuse with a reason.

- **Add a bold/careful dial with a monotone exam** — FEATURE — value 4 — effort S — risk low — category: user control
  Why: the user's only levers are prose steers. One setting per project moves the false-stop and false-go budgets together. Assumption: users want one knob, not the bars.
  Done when: sweeping the dial over a fixed scenario set gives monotone non-decreasing stop counts, and the dial can never alter guard categories.

- **Headline the user's minutes spent** — FEATURE — value 4 — effort S — risk low — category: reporting
  Why: asks.json timestamps and answer latencies exist but nothing totals them. Weekly: minutes Sampo took of the user (answers, corrections) against estimated minutes its goes saved.
  Done when: `sampo scorecard` prints the figure with its numerator, denominator and command, and an empty week prints "no data", not zero.

- **Map earned autonomy per area** — FEATURE — value 4 — effort M — risk med — category: trust
  Why: gen-0's goal is to ask less, but trust is global. Areas such as paths, languages and kinds of work where goes were never corrected over N closes earn a "just go" status, and a correction in an area revokes it. Never applies to guard categories.
  Done when: a planted correction in one area flips only that area's status in the next read, and the map is visible in the final report.

- **Digest only the bets that surprised** — FEATURE — value 3 — effort S — risk low — category: reporting
  Why: the user reading the final report needs signal. Settled bets that contradicted ≥ 85% confidence head the report, and everything calibrated stays collapsed. Assumption: the user acts on surprises, not on hits.
  Done when: a fixture with 40 settled bets yields only the contradicting ones above the fold, each with its stated chance.

- **Wild: Heat-map the diff by Sampo's own doubt** — FEATURE — value 4 — effort L — risk med — category: review
  Why: the report claims have a confidence, but the user can't see where in the diff the doubt sits. Each hunk gets a computed uncertainty from sample disagreement, novelty and missing tests nearby. The user reviews only the hot hunks. Assumption: hunk-level scores track later reverts better than chance.
  Done when: on closed tasks with later re-fixes, the re-fixed hunks rank in the hottest third more often than the 1/3 expected by chance (backtest AUC reported with a bar stated first).

- **Wild: Turn a false go into debt that tightens its area** — FEATURE — value 3 — effort M — risk med — category: learning
  Why: today a missed bet only moves a bucket a month later. Each false go is logged with its repair minutes and tightens thresholds in that area until a run of correct goes repays it. Debt is visible and capped.
  Done when: a planted false go raises that area's stop propensity on the next scenario of the same class and lowers it again after repayment, with no change elsewhere.

- **Wild: Generalise the user's answer into a ruling and test it on a lookalike** — FEATURE — value 4 — effort L — risk high — category: precedent
  Why: the user's answers to stops are labels that train nothing. After an answer, Sampo proposes a one-line ruling for a one-tap yes. The ruling must pass a pair: a same-class twin where it now goes, and a lookalike of a different class where it still stops. It never covers a guard category. Assumption: rulings stay narrow enough to avoid false goes.
  Done when: for 9 answered stops, an accepted ruling resolves the twin without asking and still stops the lookalike, graded by the transcript's stop count.

Next question: Which repair costs does the user actually pay in minutes (re-fixes, reverts, corrections), so that cost-priced stops use measured numbers and not guesses?
Next question: How does the user tell "you asked me something silly" from "you asked something I'm glad you did", and is that recorded anywhere a rule could learn from?
