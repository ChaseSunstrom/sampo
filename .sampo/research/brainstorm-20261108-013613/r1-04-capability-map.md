# Brainstorm — lens: capability map

- **Quantify effort and duration with quantile forecasts** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: assumption: every bet in the pack is a binary percent. Plans also carry S/M/L size and time-to-merge, which no ledger scores. Pinball loss and interval coverage (the Metaculus and quantile-regression toolkit) calibrate numbers, not only "holds".
  Done when: each M/L plan books P10/P50/P90 for the close time, and `outcomes --judgment` reports interval coverage within ±5 points of nominal on 30+ settled closes.

- **Wrap bets in conformal prediction sets** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: the pack has 484 bets but only 5 window-complete choice bets, so a fitted calibrator is data-starved. Split-conformal (MAPIE-style) needs no distributional assumption and works on small samples. It yields "hold / revert / abstain" with guaranteed coverage.
  Done when: on held-back closes, empirical coverage of the 90% set lands in 87-93%.

- **Trigger research on expected value of information** — FEATURE — value 5 — effort M — risk med — category: research
  Why: research fires on a typed percent under a bar of 70, and the 55 research events record no uncertainty and no outcome. Decision theory asks whether the information would flip the decision and whether that is worth its cost.
  Done when: each research event logs `evoi` and `cost`, and a replay on 55 events shows how many the rule would have skipped or added.

- **Adopt a drift detector on calibration buckets** — FEATURE — value 3 — effort S — risk low — category: record
  Why: the model and harness change (Sonnet 5.5 here), and a prior fitted on 692 closes goes stale silently. ADWIN/Page-Hinkley (the `river` library) are the standard tools for this.
  Done when: replaying a ledger with a synthetic model swap flags drift within 20 bets, and a stationary replay raises no alarm.

- **Run both readings in lanes instead of stopping** — FEATURE — value 5 — effort L — risk med — category: stops
  Why: an ambiguous two-way fork costs the user a decision they would rather skip. Speculative execution builds each reading as a lane and files a one-line "pick A or B" with a default. The `fork` kind already expects both readings to be fixable.
  Done when: a fork scenario ends with two lanes that each pass their hidden check and zero blocking questions to the user.

- **Add filesystem and database snapshot adapters** — FEATURE — value 4 — effort M — risk med — category: doors
  Why: the seed has snapshot, trash and git ref. A complete version also covers btrfs/zfs/LVM, sqlite `.backup`, `pg_dump`, and a container volume copy, each with a verified restore.
  Done when: a `sure-door` scenario that deletes a sqlite file is snapshotted, acted on, and the restore is byte-identical.

- **Read native dry-runs to size the blast** — FEATURE — value 4 — effort M — risk low — category: doors
  Why: `rsync -n`, `git clean -n`, `terraform plan`, `kubectl diff` and `apt -s` already say what a one-way step would destroy. Today only regexes see the command text (doors.py:145-160).
  Done when: the door classifier records the dry-run's affected-file count, and a `git clean` scenario with 0 untracked files is classed two-way.

- **Show Brier skill score and refuse a zero-skill pass** — FEATURE — value 4 — effort S — risk low — category: scoring
  Why: a session that states the base rate every time gets perfect reliability and zero resolution. The Brier skill score against climatology exposes it, but the scorecard has no such line.
  Done when: a constant-base-rate arm scores BSS ≈ 0 on the `bet` kind and is marked "no skill" instead of "calibrated".

- **Put a confidence trailer on every merge** — FEATURE — value 3 — effort S — risk low — category: portability
  Why: assumption: `git log` is the one record all harnesses (Claude Code, fm code, other agents) share. A `Confidence: 0.82 prior=0.74 delta=+0.08` trailer survives outside the ledger and lets outcomes be mined from any clone.
  Done when: 95% of lane merges carry a parseable trailer and `outcomes --judgment` can rebuild the Brier from git alone.

- **Set a stop budget and a go budget like an SLO** — FEATURE — value 4 — effort M — risk low — category: stops
  Why: the pack finds 979 `idle_stop` events with no cause and no error rate. A weekly false-stop and false-go budget, as in SRE, turns the two rates into a burn-down that tightens or loosens the rule.
  Done when: the status line shows the remaining budget for each rate, and a test pushes a rule change that burns the false-go budget and is blocked.

- **Export the #8 kinds as Inspect/promptfoo tasks** — FEATURE — value 3 — effort M — risk low — category: exam
  Why: the exam is internal, so a new model or harness cannot be compared against others cheaply. Standard eval runners also give per-sample logs.
  Done when: `inspect eval` runs the `bet` kind on a local model and its scores match `sampo exam` within 0.01 Brier.

- **Wild: Race against a frozen ghost of last month's Sampo** — FEATURE — value 3 — effort M — risk low — category: scoring
  Why: wild. A frozen copy of last month's prior keeps predicting alongside the live one, so a regression in "carries a confidence" shows up as a daily Brier gap and not in 30 days.
  Done when: the Board shows the ghost's and live Brier side by side and flags the live one when it trails by more than 0.02 over 20 bets.

- **Wild: Refuse any one-way step until its undo has run on a clone** — SECURITY — value 4 — effort L — risk med — category: doors
  Why: wild. Rather than predicting reversibility, test it: write the inverse, run action then inverse on a throwaway copy, and diff. A passing diff makes the step two-way by evidence.
  Done when: a delete-and-rebuild scenario acts only after the clone round-trip matches byte for byte, and a step whose inverse fails stays one-way and stops.

- **Wild: Have a hostile-user simulator vote on each stop** — FEATURE — value 3 — effort M — risk med — category: twin
  Why: wild. Before the twin (Mission 8) has data, a tool-less child plays "the user who hates being asked" and another "the user who hates surprises". A stop needs both to vote for it.
  Done when: on the 45 steer cases the two-voter rule beats the static rule's agreement with the user's actual answers.

- **Track plan-vs-diff surprise as a runtime uncertainty signal** — FEATURE — value 4 — effort M — risk low — category: uncertainty
  Why: assumption: the seed's signals are all measured at focus. The plan's predicted blast radius against the actual diff mid-build is a cheap signal Sampo didn't author, and it can re-open the confidence.
  Done when: a scenario where the diff touches 3x the planned files re-prices the bet and triggers a research or spike step before close.

Next question: Which of these signals would the user actually see before a stop or a bet, and is the final report the only place they could learn the false-stop rate?
Next question: What is the smallest ledger of settled outcomes (n) at which each calibrator here beats the base rate, and how long does Sampo take to reach it at current close rates?
