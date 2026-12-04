# Brainstorm — lens: one-shot quality: fewer review rounds, fewer escapes, class-level fixes

- **Freeze acceptance tests in fix rounds: add allowed, edit or delete refused** — FIX — value 5 — effort S — risk low — category: test integrity
  Why: 913 of 941 fix rounds ran no test, and a fixer can pass a finding by weakening an assertion. Assumption: some of the 723 follow-on changes-asked rounds do this, but the pack doesn't count it.
  Done when: a seeded fix round that deletes one assert is refused before review, and the refusal names that assert's line.

- **Fold a finding's class into one sweep after it recurs in three lanes** — FIX — value 5 — effort M — risk med — category: class fixes
  Why: round-2+ findings repeat across tasks (docs/CHANGELOG 2,964, security 1,343, edge 3,301). Assumption: the same fingerprint in three lanes is one class, not three instances.
  Done when: a fingerprint landing in three lanes opens one sweep task that lists the rule and every matching site, and no further lane for that fingerprint opens until that sweep exists.

- **Fingerprint each finding across rounds** — FIX — value 4 — effort S — risk low — category: review convergence
  Why: 17,344 round-2+ findings over 280 tasks are counted per round as new. Assumption: many restate an unchanged hunk, which the pack doesn't separate out.
  Done when: replaying the ledger gives each round-2+ finding a stable fingerprint (file, rule, symbol) and prints the restated share per task.

- **Refuse fix hunks that no open finding cites** — FIX — value 4 — effort S — risk low — category: fix scope
  Why: edge (3,301) and unswept-sibling (921) findings are likely defects the fix itself introduced. Assumption: stray hunks cause them; the pack doesn't measure that.
  Done when: a fix round whose diff has a hunk outside every cited finding's lines is refused, and the refusal names the stray file and line.

- **Escalate a fix loop at its first self-revert** — FIX — value 4 — effort S — risk low — category: oscillation
  Why: 723 of 955 changes-asked rounds were followed by another changes-asked. Assumption: some of them restore a hunk an earlier round removed, which a loop cannot converge on.
  Done when: on replay, every round that restores an earlier-removed hunk is flagged, and the lane parks for a lead decision instead of starting another round.

- **Agree each fix plan with the reviewer before any edit** — FEATURE — value 4 — effort M — risk med — category: fix planning
  Why: a one-turn plan check costs far less than a five-lens re-review (381 paid re-reviews ran all 5 lenses, USD 322.82). Assumption: most rejections come from the approach, not the code.
  Done when: on a replay of 50 changes-asked lanes, each finding has an accepted plan before its edit, and changes-asked rounds per lane fall below the 723-of-955 baseline.

- **Backtest each new test against the commit its escape landed in** — FEATURE — value 4 — effort M — risk low — category: test bite
  Why: wild — 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case, yet no test is checked for ever failing on the real defect. The pack also shows no known-bad result for the cold reviewer or the Haiku second read, so their verdicts are unmeasured.
  Done when: each new test runs at the commit where its escape was introduced and must fail there, or it is marked no-bite with that commit named.

- **Require a negative-space list in every builder report** — FEATURE — value 3 — effort S — risk low — category: scope honesty
  Why: wild — 163 escapes are defects the builder never looked at. Assumption: a list of siblings it chose not to change would surface those before review.
  Done when: each builder report carries the unchanged-sibling list, and each escape whose file appears in no such list is tagged "unconsidered" in the ledger.

- **Regenerate from the brief after a second changes-asked instead of patching** — FEATURE — value 3 — effort M — risk med — category: regeneration
  Why: wild — patching may carry round one's mistakes into round three. Assumption: a fresh builder working from the brief and open findings converges faster than continuing; the pack doesn't measure it.
  Done when: on 20 replayed lanes at a second changes-asked, regenerated and continued diffs are scored by the same lenses, and a table prints both first-pass rates.

- **Commit each accepted finding separately** — CLEAN — value 3 — effort S — risk low — category: revertibility
  Why: assumption: fix rounds land as one diff, so one bad fix can't be reverted without the others. The pack doesn't say how rounds are committed.
  Done when: each accepted finding maps to one commit, and reverting any single commit on replay leaves the other findings' tests green or names the coupling.

Next question: Of the 163 escapes, how many came from builders that never listed their unchanged siblings, and would a per-footprint escape rate have flagged those lanes before they started?
Next question: Does the ledger record which hunk each finding cited, so a stray-hunk refusal could be checked against past rounds?
