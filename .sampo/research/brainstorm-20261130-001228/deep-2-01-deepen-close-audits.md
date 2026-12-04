# Brainstorm — lens: deepen: close audits

- **Re-attest audits when the tree hash is unchanged** — FIX — value 5 — effort S — risk low — category: close audits, tree hash
  Why: "audits predate the lane tip" refuses 876 times and costs 896 h, because freshness uses the tip's commit time, so a no-op commit voids a valid audit of the same tree. Builds on "key by tree hash" by recording a re-attestation row instead of a refusal.
  Done when: a commit that leaves the tree hash unchanged closes on the existing audit, and the "predates the lane tip" refusal count for that case is 0 in a replay of the 8-day ledger.

- **Carry audits across rebases and squashes by patch-id** — FEATURE — value 4 — effort S — risk low — category: close audits, rebase
  Why: a lane rebased onto a moved trunk changes its tip, so an audit of an identical patch is refused. Assumption: rebases are common enough in the 531 landed lanes to matter, since the refusals show the tip moves often.
  Done when: a rebased lane whose `git patch-id` matches the audited patch closes without a new audit, and a test covers a squash with an unchanged patch.

- **Merkle-reuse audit verdicts per file** — PERFORMANCE — value 4 — effort M — risk med — category: close audits, reuse
  Why: "no audit recorded" (586 refusals, 1,519 h) and the audit cost show that whole-tree audits rerun on every change. Per-file content hashes let a new commit reuse verdicts for files it did not touch.
  Done when: a commit touching one file re-audits only that file's closure, and the replay shows audit calls fall in proportion to changed files.

- **Put the audit inside the builder's loop as a tool** — FEATURE — value 5 — effort M — risk med — category: close audits, builder
  Why: close refusals cost hours, not seconds, because the builder only learns of an audit gap at close. "Audit each builder commit as it lands" is in the category already; this makes the verdict available to the builder before it reports done.
  Done when: a builder that calls the audit before reporting done produces zero "no audit recorded" refusals on a replayed task set.

- **Return a fill-in patch instead of a refusal** — FEATURE — value 4 — effort M — risk med — category: close audits, refusal
  Why: 1,582 audit refusals and 586 field refusals send the builder back for paperwork the audit could have drafted. Overlaps T-8611 close paperwork, but this moves drafting into the audit verdict itself.
  Done when: every audit refusal carries a diff-applicable patch for the missing lines, and a builder applying it closes without a second round.

- **Audit tiers by blast radius, with no agent for docs or config** — PERFORMANCE — value 5 — effort S — risk low — category: close audits, cost
  Why: the lead spends 71% of priced spend and audits run the same path for a CHANGELOG line as for a scheduler change. Docs-only and config-only diffs can be checked deterministically.
  Done when: a docs-only diff closes with no model call, recorded as a zero-USD audit row, and the cost of the replay falls by the share of docs-only lanes.

- **Audit the merge result, not each lane, in the land train** — PERFORMANCE — value 4 — effort M — risk med — category: close audits, land train
  Why: 290 land trains each audit lanes alone, yet the trunk-red check refuses 791 h. One audit of the merged tree per train covers the interaction that the lane audits miss.
  Done when: a train of three lanes runs one merged-tree audit, and a planted cross-lane conflict is caught by that audit and not by postmerge.

- **Predict the close refusal before the audit runs** — FEATURE — value 3 — effort M — risk med — category: close audits, prediction
  Why: 1,868 wasted lead turns come from refusals that repeat on retry, and the same 64 tasks hold 72% of gate refusals. Assumption: a small model fed the diff and the refusal history can predict most refusals well enough to skip a doomed run.
  Done when: on a held-out replay, the predictor flags at least 70% of refused closes before the audit runs, and a false-positive rate is logged.

- **Wild: Audit receipts travel with the commit** — FEATURE — value 3 — effort L — risk med — category: close audits, attestation (wild)
  Why: audits live in the ledger, so a clone or a human reviewer cannot verify a close. Store a signed receipt as a git note keyed by tree hash, in the style of in-toto attestations, so any clone checks it offline.
  Done when: a fresh clone runs `fm close verify` on a landed task and gets the same verdict as the ledger, with no ledger present.

- **Wild: Adversarial auditor must break the claim** — FEATURE — value 4 — effort L — risk high — category: close audits, adversary (wild)
  Why: the audit reads a diff and asks whether it looks right, which lets the same blind spots through as the builder. A second agent tries to write a failing test for the claim, and close needs that test to fail on the old tree and pass on the new one.
  Done when: on the 163 escape cases, the adversarial auditor writes a failing test for at least half of them before the fix lands.

- **Wild: Replay every close audit when trunk goes red** — FEATURE — value 4 — effort M — risk low — category: close audits, post-mortem (wild)
  Why: 163 escapes were found later by FIX tasks, and the ledger does not say which closed audit missed them. Replaying the audits of the tasks that touched the red paths would name the audit that passed a defect.
  Done when: a red trunk produces a ranked list of closed tasks whose audit covered the offending paths, and each escape in the ledger is linked to one audit row.

- **Wild: Audit cost as a budget the lead can spend** — PERFORMANCE — value 3 — effort M — risk med — category: close audits, budget (wild)
  Why: the lead's turns cost more than the builders', and audit calls are invisible in per-lane cost. Give each lane an audit allowance in USD, shown to the lead, which picks a cheaper tier when the allowance runs low.
  Done when: a lane that reaches its allowance gets the cheaper tier on its next audit, and the usage row records the tier chosen.

Next question: Which audit refusals did the builder's own commit message or lane notes already contain the answer to, and would a read of those notes have closed the task on the first pass?
Next question: What share of the 1,519 h of "no audit recorded" time falls in the window before a builder's first commit, and would the audit tool in the builder loop have been called at that point?
