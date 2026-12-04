# Brainstorm — lens: oracle-free checking: metamorphic, differential and invariant checks

- **Shift the clock and expect the same decisions** — FEATURE — value 4 — effort S — risk low — category: time invariance
  Why: the scorecard, forecasts, holds and "hourly tick turns a measure past its bar for two ticks into a task" all read timestamps. A fake clock exists, but nothing checks that results are invariant to the clock's origin. Pinned wall-clock assumptions are the likely bug class (the 5-hour window premise was one).
  Done when: replaying one recorded ledger with every timestamp shifted by +37 days, a DST boundary and a UTC offset gives the same scorecard, holds and filed tasks. Any difference names the field that read absolute time.

- **Scale the budget and expect the same behaviour** — FEATURE — value 4 — effort S — risk low — category: homogeneity
  Why: SESSION_K moved from 2 to 4 on a rationale that no longer holds, and the spend cap is "between share checks". Multiplying every cost and the cap by k should leave the hold, wave and degrade decisions unchanged. Raising only the cap should never reduce what is filed. Both are checkable without knowing what the right spend is.
  Done when: a test runs the Kalevala driver against a fake `claude` at k=1, 3 and 0.1 and gets identical decision sequences, and a raised cap never lowers the filed count.

- **Vary the wave size and compare what gets filed** — FEATURE — value 4 — effort M — risk low — category: differential
  Why: SESSION_K is a tuning knob with no oracle for the right value. With a deterministic fake session, waves of 1, 2 and 4 must file the same set of tasks, modulo order, and K=1 is the sequential reference for the others.
  Done when: `sampo exam kalevala --vary-k` prints "same filings" for K in {1,2,4,8}, or the diff between the filed sets.

- **Check merge-train confluence against plain git** — FIX — value 4 — effort M — risk med — category: differential
  Why: merged-but-open lanes starved builders, and GitHub got no code for hours because priority trains never shipped. The train is a second implementation of merging. For lanes touching disjoint files, any enqueue order should give the same final tree as `git merge` in sequence. Overlapping lanes should conflict in both implementations.
  Done when: a randomized fixture of 3–6 lanes, permuted over enqueue order, gives a tree hash equal to the git reference for the disjoint cases and agreeing conflict verdicts for the overlapping ones.

- **Flip every documented constant and expect the docs check to fail** — FEATURE — value 4 — effort M — risk low — category: docs vs code
  Why: the SESSION_K change left stale prose, and MASTER.md and the README carry many numbers. A mutation harness changes each constant that the docs cite (caps, K, thresholds, UNMERGED_MAX) in a scratch copy. The docs-vs-code check must go red for each one. A survivor means a claim the checker cannot see.
  Done when: `sampo prove --docs --flip-constants` lists survivors, with a baseline of zero unflagged constants that appear in prose.

- **Make bug-preserving rewrites invisible to `sampo find`** — FEATURE — value 3 — effort M — risk low — category: metamorphic
  Why: the standing rule says detection is "never hand-written per language", and exam recall is reported per language. Rename identifiers, reorder functions, wrap in a module or add comments around a planted bug. The finding set should stay the same modulo location. The free first pass shouldn't depend on layout.
  Done when: over the exam's planted-bug repos, the finding set is identical after four semantics-preserving transforms. Every variance is filed as a scenario.

- **Paraphrase the prompt and expect the same skill offer** — FEATURE — value 4 — effort M — risk low — category: routing invariance
  Why: skill routing by hook, `which` and the library index run per model with only pointers resident. The correct skill is unknowable, but invariants are free. A paraphrase, added irrelevant context or a typo should not change the offered pointer. Negating the request should not offer the same skill with higher confidence.
  Done when: a corpus of 50 real prompts × 5 transforms shows an offer-stability rate on the scorecard, and unstable prompts become routing scenarios.

- **Test statusline and phone card for width-monotone truncation** — FEATURE — value 3 — effort S — risk low — category: surfaces
  Why: the surfaces are statusline, Board, notifications and a pane painted by Claude Code. At 40, 80 and 200 columns, each narrower render should be a prefix or priority-subset of the wider one. The most important item must survive at every width.
  Done when: a property test over recorded states and widths 20–240 shows no narrower render that contains an item the wider one lacks, and the top item is present at every width.

- **Wild: run a doppelgänger repo** — FEATURE — value 3 — effort L — risk low — category: overfit detection
  Why: assumption: Sampo and its exam leak repo-specific names and paths into decisions. Generate a renamed, file-shuffled twin of a fixture repo. Run the loop with a deterministic fake agent on both. Decisions should match once names are mapped back. A divergence marks a hard-coded assumption.
  Done when: `sampo exam twin <repo>` prints either "isomorphic" or the first diverging decision with its input. Wild.

- **Wild: give every mutating verb a registered inverse** — FEATURE — value 3 — effort M — risk med — category: round trip
  Why: update, rename, lane create/reap, install and macros all mutate state. Run the verb and then its inverse (update then rollback, create then reap, enqueue then cancel) in a scratch home. The state-folder hash should return to the start. The verbs with no inverse are the ones to list.
  Done when: a table of verb→inverse is tested over fixtures, and `sampo doctor` lists verbs with no registered inverse. Wild.

- **Wild: compare decisions across harnesses from one recorded event** — SECURITY — value 4 — effort M — risk med — category: cross-harness differential
  Why: Sampo claims to work on Claude Code, Codex, Gemini CLI and opencode, and the Ward guards each. Feed one canonical corpus of command events through each adapter's hook-translation layer. The allow/deny verdict must be the same everywhere. A mismatch names an adapter that fails open.
  Done when: a parity matrix of adapters × 200 events prints zero verdict disagreements or lists them. Wild.

- **Check that compact output carries the same verdict as raw** — FIX — value 3 — effort S — risk low — category: differential
  Why: T-0828 (compact output rollout) cuts what enters context. For a corpus of real test, build and git outputs, the pass/fail and the failing-test set extracted from the compact form must equal those from the raw. Shuffling, ANSI wrapping and interleaved stderr must not change them either.
  Done when: the verdict from compact equals the verdict from raw on 100% of the corpus, and the transforms are applied to a held-out slice.

- **Replay everything through a double-ledger and check conservation** — CLEAN — value 3 — effort M — risk low — category: invariants
  Why: tasks, spend, lanes and holds are each kept in separate files (counters vs truth diverged in the 22 "unmerged" lanes case). Declare conservation laws, for example lanes created = merged + reaped + open, and spend per round = the sum of the step ledger. Check them at every tick and after every verb.
  Done when: `sampo doctor --invariants` evaluates at least 10 named laws and fails on a seeded counter drift.

Next question: which of these transforms (clock shift, scale, reorder, rename) has actually exposed a bug in the last 30 days when applied by hand?
Next question: are there any outputs where no transformation could change the result, so that a metamorphic check would be vacuous?
