# Brainstorm — lens: deepen: trust

- **Make `task prove` honest in lanes, then audit history** — FIX — value 5 — effort M — risk low — category: trust
  Why: T-3841 and T-3842 passed "start tree + 0 test file(s)" in a lane for a test that was red before the fix, so every FIX proof made in a lane since is suspect. Fix the lane diff base, then replay old proofs.
  Done when: a fixture lane with a red-first test fails `task prove` on the start tree and passes only with the fix. A sweep command lists every closed FIX whose proof said "0 test file(s)".

- **Prove the proof by base-tree re-run** — FEATURE — value 5 — effort M — risk low — category: proof integrity
  Why: the lane bug shows a proof can be green without testing anything. Every proof is re-run on the base tree in a clean worktree by a different process than the one that wrote it, and must be red there.
  Done when: a planted no-op test is rejected, and each proof receipt records the base-red and head-green exit codes.

- **Require a proof class on every scout finding** — FEATURE — value 5 — effort M — risk low — category: scout
  Why: the initiative's bar is "prove each". Classes: `failing-test`, `repro-command`, `static-rule+witness`, `unproven`. An `unproven` finding goes to a digest and never becomes a task or a lane.
  Done when: filing a finding with no class is refused, and the exam shows zero filed `unproven` findings.

- **Plant a canary bug before believing a zero** — FEATURE — value 4 — effort M — risk low — category: scout calibration
  Why: "scan found nothing" can't be told from "scan is blind" in an unfamiliar language. Each scan plants a reversible bug in a scratch copy, in the repo's language, and a scan that misses it reports "blind in <lang>", not "clean".
  Done when: a scan with a detector deliberately disabled prints "blind", and the repo is byte-identical afterwards.

- **Backtest the scout on the repo's own fixed bugs** — FEATURE — value 5 — effort L — risk med — category: calibration (wild)
  Why: any repo's history holds labelled ground truth: a fix commit plus the test that came with it. Check out the parent of each recent fix, run the scout, and score whether it would have found that bug. Recall and noise are then measured per repo, not assumed. This answers "what ground truth exists" without a synthetic set.
  Done when: `sampo scout --backtest N` prints recall and false-alarm count over the last N fix commits of a fixture repo with 3 planted fix commits.

- **Give each detector a precision ledger and a surfacing cap** — FEATURE — value 4 — effort M — risk low — category: noise
  Why: the open question about false-alarm cost. Each detector keeps accepted, dropped and ignored counts per repo. A detector under the precision floor is muted to the digest, and at most N findings surface per run.
  Done when: a fixture detector with 0 of 10 accepted stops surfacing, and a hand unmute restores it.

- **Climb an autonomy ladder per finding class** — FEATURE — value 4 — effort M — risk med — category: autonomy
  Why: the Kalevala rules say unprompted actions stay local and reversible. Rungs per (class, area): report, draft a failing test, fix on a lane, ask to merge. A rung is earned by N accepted outcomes and lost on one revert, and the rung is recorded with its evidence.
  Done when: one revert drops a class a rung and the next run honours it with no config edit.

- **Autopsy every turn-off** — FEATURE — value 4 — effort S — risk low — category: trust feedback
  Why: the user said nothing about the false-alarm threshold, so measure it. When initiative is disabled, muted or a finding dismissed, ask one optional question (noise, wrong, scary, slow) and file the answer against the detector. Repeated reasons become a task.
  Done when: a dismiss with a reason lands in the detector ledger and shows in `sampo scorecard`.

- **Hash-prove the scan's footprint** — SECURITY — value 4 — effort S — risk low — category: local-only guarantee
  Why: "unprompted stays local and reversible" is a claim. A manifest of tree hashes, git refs and config before and after a scan, and a network-call count, confirms that nothing outside `.sampo/` changed and nothing left the machine.
  Done when: a scan whose detector writes a stray file fails the footprint check with that path named.

- **Pin the scout's own proof class before it self-modifies** — FEATURE — value 4 — effort M — risk med — category: self-modification
  Why: Kalevala's engine improves itself. A change to scout code must hold or raise the backtest recall and the canary pass rate on a frozen planted-defect set, or it is refused. This stops the proof tool from drifting to match its own output.
  Done when: a scout patch that drops canary recall by one case is refused with the case named.

- **Wild: a cold twin reproduces each fix from the finding alone** — FEATURE — value 4 — effort L — risk med — category: cold verification (wild)
  Why: if a different model, given only the finding text, can't write the same failing test, the finding is vague or the fix was luck. Findings the twin can't reproduce are downgraded to `unproven`.
  Done when: a fixture finding with a missing repro step is downgraded, and the cold read's cost is shown per verified result.

- **Wild: a "green-means-what" score per repo** — FEATURE — value 3 — effort M — risk low — category: test trust (wild)
  Why: a repo whose tests stay green under mutation is untrustworthy ground for proofs. Combine `bench guard --mutate` survivors, the share of flaky tests and the coverage of changed lines into one 0–5 score. Scout shows it before any "all green" claim and sets how much a pass counts as proof.
  Done when: a repo with a no-assert test suite scores below 2 and its proofs are labelled "weak ground".

- **Wild: guest postcard, a zero-footprint scan that leaves one page** — FEATURE — value 3 — effort M — risk low — category: first contact (wild)
  Why: scanning a repo that isn't the user's needs a trust-first mode. Work runs in a temp worktree copy, writes nothing to the repo, and emits one self-contained HTML page of the ranked, proof-classed findings with the footprint hash on top.
  Done when: scanning a read-only mounted repo succeeds and produces the page, and `git status` is clean afterwards.

- **Replay the scout's weekly record as a trust report** — FEATURE — value 3 — effort S — risk low — category: reporting
  Why: the trust ideas above give no single place to see them together. Weekly: proofs re-verified, canary pass, detector precision, rung changes and turn-off reasons, put into `sampo scorecard` with a model-free bar.
  Done when: two ticks past the bar open a task automatically, with the numbers in the task.

Next question: What is the false-alarm budget per week at which this user stops reading scout output, and can it be inferred from how fast they currently dismiss or ignore Foreman-filed items?
Next question: Which lane-based proofs were closed before the T-3841 fix, and how many of them would still be red when re-run on their base tree?
