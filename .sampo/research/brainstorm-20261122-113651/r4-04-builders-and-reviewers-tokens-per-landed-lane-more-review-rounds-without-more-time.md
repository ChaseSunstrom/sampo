# Brainstorm — lens: builders and reviewers: tokens per landed lane, more review rounds without more time

- **Batch review by finding class across lanes** — FEATURE — 5 — M — med — category: review batching
  Why: 11+ lanes parked in shared modules and repeated flake/conflict classes; one reviewer pass over N lane diffs for one defect class can emit per-lane patches.
  Done when: one model run reviews at least 3 lanes for one shared class and tokens per landed lane fall without post-land defects.

- **Make each review round a discount contract** — PERFORMANCE — 5 — M — low — category: review economics
  Why: security fixes took 2–4 rounds and five audit texts; a round that only restates findings spends tokens. Each round must reduce open-risk score or auto-close.
  Done when: rounds per lane fall while first-try landing rate stays stable and prose-only rounds are rejected.

- **Put a finding-cost map in builder briefs** — FEATURE — 5 — S — med — category: builder cost
  Why: builders return, reviewers find issues, fix rounds repeat; compile expected cost per finding class from history and attach top risks with pre-approved patch sketches.
  Done when: builders fix highest-cost risks first and first-round findings fall for mapped classes.

- **Review criterion contracts instead of whole diffs** — FEATURE — 4 — M — med — category: review scope
  Why: briefs already have acceptance criteria and verify commands; map each criterion to tests, commands, and changed closure so review checks the contract, not all context.
  Done when: reviewer token spend drops while a replay test proves the same criteria coverage.

- **Issue per-lane review discount certificates** — FEATURE — 4 — M — low — category: review evidence
  Why: five accept audits and repeated review classes; deterministic cards/tests can prove a finding class is already checked before a model spends tokens.
  Done when: certified lanes skip at least one full round and certified classes do not return as post-land reds.

- **Weight reviewer lenses by measured calibration** — FEATURE — 4 — M — low — category: lens calibration
  Why: fixed rounds waste tokens when noisy lenses fire; score each lens by past false-positive and miss rate from closed lanes.
  Done when: low-calibration lenses lose round share and tokens per accepted finding fall.

- **Deduplicate review findings by signature** — CLEAN — 4 — S — low — category: finding dedupe
  Why: the same root cause appears across lanes and rounds; content-address signatures over changed symbol, test class, and command collapse repeats.
  Done when: repeated findings cite one canonical evidence pack and duplicate review tokens drop.

- **Checkpoint timed-out review rounds** — FIX — 3 — S — low — category: round continuity
  Why: load caused 73 slow hooks and skipped notes; a timed-out review should not restart from zero. Persist open findings, statuses, and evidence hashes.
  Done when: a forced timeout resumes the same round without re-reading the diff or losing a finding.

- **Run a review auction for the next round** — FEATURE — 3 — M — high — category: review auction
  Why: (wild) security rounds consume many tokens; local reviewers bid a small token budget to find the highest-severity defect, and false bids reduce future budget.
  Done when: auctioned rounds find the top defect as often as fixed rounds in A/B at lower cost.

- **Collapse multi-round reviews into one receipt** — FEATURE — 3 — M — high — category: review collapse
  Why: (wild) 2–4 rounds re-read context; make each round a branch with a risk-score snapshot, then collapse non-binding rounds into one review receipt.
  Done when: three rounds land as one receipt and only the binding round is charged.

- **Run a shadow review lottery** — FEATURE — 3 — S — high — category: review lottery
  Why: (wild) we do not know which rounds are load-bearing; randomly withhold a low-risk round and require a shadow checker to prove no new post-land defect appears.
  Done when: withheld low-risk rounds produce no new post-land defects for one week and saved tokens are reported per lane.

Next question: Assuming review rounds are the largest context re-read source, what hard per-lane token ceiling and per-day Claude budget should the discount contract shed against?
Next question: Which reviewer lens currently has no measured false-positive or miss baseline, so the calibration ledger cannot rank it?
