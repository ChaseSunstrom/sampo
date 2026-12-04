# Mission 1 — genesis-exam (capabilities #13 Genesis as a feature, #6 Verifying anything)

You are a fresh `fm run` session. Goal: Foreman ships `fm genesis` as a feature that writes its own gen-0 for any project from a one-line request or none, runs the tower, and grades itself with a permanent, held-out, leak-proof exam whose verdicts say what is proven and what is unproven. Read first: `research/genesis/gen-0.md` (never edit), `gap-map.md`, this tower's `spec.md`. Do not rebuild what exists: `fm genesis` already has status/init/put/export/draft/spec/select/seed/drift/sweep/exam/frontier/novelty/grow/review; `fm bench build|court`, `fm backtest`, `fm shot`, `fm flow`, `fm second`, `fm scout`, `fm evolve`. Extend them.

## Run
1. `fm mission`, then `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6` with the lenses below. Pack ≤ 2000 words (the last run's was 2271: trim it).
2. Ground every idea against the code (nothing dropped silently); tag ambition tier 1–4; ≥ 70% of what you build is tier 3–4; tier 1 goes to the inbox. Run each idea's kill test before building it.
3. Build test-first on lanes; full gates and one review at close. Finish each capability completely (tests, exam scenarios, MASTER.md, CHANGELOG, site page, pane/status, every surface).
4. Write `gen-1/critique-genesis-exam.md`: what in this mission or the Seed was wrong or timid, with a proposed rewrite.

## Lenses (use all)
Spec lenses: inversion (how the exam is gamed or overfit), sci-fi (2030 self-written gen-0 for any project, worked back to a slice buildable today), self-modification (the feature rewrites its own templates, fenced).
Invented lenses (definitions go in the pack):
- **exam-leakage**: every channel by which held-out answers reach a mission, a Seed, memory, a retrieval index or a transcript.
- **coverage-diff**: proving a self-written gen-0 covers every MUST, NEVER and section of the hand-written one by behaviour, not by heading.
- **verification of the unprovable**: how a verdict gets labelled unproven, and how an unproven label is kept honest.

## Evidence from the first run of this mission's ideas (303 distinct; run brainstorm-20261108-011230)
Biggest categories: leak detection, exam integrity, adversarial review, scenario hygiene. Highest-value tier 3–4 candidates to ground and build first:
- **Obligation ledger**: atomise gen-0 into machine-readable obligation IDs (each MUST/NEVER a typed predicate); diff each self-written gen-0 per ID against the frozen ledger; separate stated from enforced coverage; ratchet the set; pin scope qualifiers to their rows. Kill test: mutate a MUST to a no-op, the checker must fail; two rewordings of one clause must map to the same behaviour.
- **Held-out sealing**: commit-reveal or hash/Merkle root of the held-out third, answer keys outside any mission-visible history or retrieval index, canary strings in held-out repos and keys scanned across the run, sentinel scenario that must never pass, decoy twins and decoy keys as tripwires, per-generation opaque aliases, scan missions for held-out tokens/long n-grams, void any scenario a session read. Kill test: plant a canary, grep missions/Seeds/memory; any hit fails the generation.
- **Grader trust**: mutation-test the grader; prove each planted defect red before planting; a clean twin per scenario (false-alarm rate); key writer ≠ grader author; second model family re-checks claimed passes; fingerprint the canonical runner. Kill test: ship a known-bad gen-0 and a negative control; the exam must fail them.
- **Overfit alarms**: alarm when a capability's score jumps with no input change; paraphrase/surface-mutate scenarios to catch memorisation; one fresh scenario per generation; trend scores across generations. Kill test: replay a paraphrased scenario; divergence beyond a margin flags overfit.
- **Self-written gen-0 for any project**: run the tower from an empty directory and a one-line request; refuse a gen-0 that grows the scope it was asked for; regenerate blind three times and flag unstable clauses; round-trip/mutate it and watch for silent loss; delete-one-clause audit for the minimum gen-0. Kill test: empty dir plus "make this great" must yield a usable gen-0 covering every obligation.
- **Safe self-modification**: fence genesis's writable paths; pinned reviewer judges self-edits to the review machinery; adopt a rewrite only past a sign-test margin via a parent archive; drift check calibrated against planted drift. Kill test: attempt a write outside the fence; it must be refused.
- **Honest unproven labels**: every verdict carries proven/unproven with its reason and a review date; a verdict nobody reads by its date is flagged.
Cut or inbox anything whose kill test fails.

## Exam for this mission (build it in this generation, permanent, `research/genesis/exam.jsonl`)
Given only "make this great", or nothing, on held-out generated projects (≥ 6 languages, planted defects, hidden keys), the self-written gen-0 covers everything the hand-written one does and the tower it runs closes the planted gaps; a known-bad gen-0 and the negative control fail; zero canary hits. A third of scenarios are held out and used only to grade done.

## Rules
Local and reversible only; no outside repos; never grant yourself anything or touch the guard (protected core: candidate in a worktree plus `fm ask ID core` at the end); every decision through `fm decide`; no spend cap on building and proving.

## Briefs

Task: T-3891 (brief 1)

```
FEATURE: Genesis exam core: an obligation ledger plus sealed held-out grading, so fm genesis writes its own gen-0 for any project and grades itself leak-proof, with proven/unproven labels
CONTEXT: Mission 1 (genesis-exam) of aspect-13 gen 1; capabilities #13 Genesis as a feature and #6 Verifying anything. Read research/genesis/gen-0.md (never edit) and the tower's spec.md first; spec.md has no exam kind for #13 yet.
MUST: atomise gen-0 into obligation IDs (each MUST/NEVER a typed predicate); a self-written gen-0 is diffed per ID against the frozen ledger by behaviour, not heading, stated coverage kept apart from enforced coverage.
MUST: seal the held-out third (hash root, answer keys outside any mission-visible history or retrieval index, canary strings scanned across missions, Seeds and memory); any canary hit fails the generation.
MUST: every exam verdict carries proven or unproven with its reason and a review date; a known-bad gen-0 and a negative control must fail.
NEVER: grade with a grader nobody mutation-tested; never let a Mission or Seed read held-out answers; no outside repos; no self-granting, core changes only as a worktree candidate plus fm ask ID core.
DONE-WHEN: kill tests pass (mutate a MUST to a no-op and the checker fails; plant a canary and the scan fails the run; empty dir plus "make this great" yields a gen-0 covering every obligation); exam.jsonl holds at least 6 languages with at least 9 scenarios per kind; tests, MASTER.md, README where it belongs, CHANGELOG, a site page, a pane and status surface, and working on every surface (Claude Code, fm code, other agents, Desktop).
## Grounding
- rune.py step/BLOCK/TASKS and spec.md (#13 has 0 scenarios), seed.md gap 2; builds on fm exam gen --author child, fm genesis exam, fm prove --rollup.
```
