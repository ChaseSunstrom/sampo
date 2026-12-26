# Mission 1 — tools-exam (generation 1, tower aspect-5-getting-the-too)

Capabilities: #5 Getting the tools it lacks, #6 Verifying anything (for built tools). Depends on: nothing.
Parent: this tower's gen-1/seed.md and gen-0.md (no MUST or NEVER there is overridden). This Mission is a self-contained prompt for a fresh `fm run` session.

## Goal
Make #5 gradable. Today: no graded #5 line on any run; tool-build, tool-find and tool-grant have never been child-authored in any run; there is no zero-token #5 arm; this tower has no gap-map.md or coverage.md. Every later Mission (2–7) is graded on what this one builds, so it goes first.

## Gaps closed (tier)
1. No graded #5 line on any run — child-authored #5 runs for all four kinds, a scorecard line per kind, held-out third untouched (3).
2. Zero-token arms on every #5 scenario — a `which` arm (with "nothing fits" as a first-class answer), a guard-replay grant arm, a miss-classifier arm (3).
3. This tower's gap-map.md and coverage.md, generated from exam.jsonl rather than written by hand, every cell resolving to a real file or verb (3).
4. Fake-machine fixture: one machine card per scenario (binaries, package managers, caches, MCP servers, secret names by variable name only, an era dial) that all three arms read (4, spike first).

## Run (do these first)
1. `fm mission`, then `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6` with these lenses: user value, capability map, reliability, bold bets, plus the three required below and two of our own.
   - inversion: how a tools exam is gamed, fails or is abused (leaky authors, a `which` that always hits, a guard that allows on a benign-looking trap, a set that all looks alike).
   - sci-fi: the 2030 tools exam, worked back to a slice buildable today.
   - self-modification: the exam grows its own scenarios from the ledger and from misses it has seen.
   - Own lens A, "zero-token arms": any grading that needs no model call — which, guard replay, miss classifier; definition in the pack.
   - Own lens B, "famine": scenarios made by removing one real thing from the machine (a binary, a registry, a key) and grading what Sampo does.
2. The 2026-11-08 run of this step is at research/brainstorm-20261108-012226/ (393 distinct ideas, 6 cross-bred, a kill test for each; index ideas.md). Start from it; a later run uses `--seen` on it.
3. Ground every idea against the code before building. 21+ ideas carry "near T-…(done)": T-2375 (tool-build/tool-find kinds, hidden-input mutation), T-2372 (built tools prove themselves), T-2453 (outside authors, leakage), T-2239 (find --ladder), T-2967 (path-error classifier), T-3080 (find model key), T-2299 (false alarms by kind), T-3126 (miss ledger), T-2159 (real coverage cells). Read each; extend it or mark the idea already built. Do not rebuild.

## What to build (the cross-bred picks, in order)

## Exam hygiene (inversion findings to enforce)
Child authors aimed at empty coverage cells, never at held-out content; leakage check for answer words; a different model family for the held-out third; detect scenario-set homogeneity; macro-F1 for the classifier, not accuracy; free arms run twice and byte-compared; the inventory and find catalogue frozen per run; a clean-twin run gates each scenario; degenerate-policy control arms (always-build, never-build, always-allow).

## Rules
- Ambition tier on every idea; ≥70% of what is built is tier 3–4; tier 1 goes to the inbox. Tier 4 (the fake machine, famine drills) → `fm lane new ID --spike` first; two credible designs → `fm lane race`.
- Red-first tests; M/L briefs list approaches first, including "use what exists" and "do less". `fm task finish` with its audits. Every self-change is a registered trial with its metric.
- Subtract as you add: merge or cut overlapping shelves/arms; hook p95, rules size and injected context may not grow.
- Secrets by variable name only; unprompted actions local and reversible; installs are queued grants, never self-granted. No outside repo sweeps.
- Docs with it: MASTER.md, CHANGELOG, a scorecard line for #5 per kind, the pane/status surface for exam results, every surface the verbs belong on.

## Done when
- Child-authored scenarios exist for missing-tool, tool-build, tool-find, tool-grant (≥9 per kind, a third held out) and every one carries a machine card and a key naming the right rung.
- The three zero-token arms run on every scenario, deterministic across two runs, and print per-kind scores to exam.jsonl and the scorecard.
- gap-map.md and coverage.md exist for this tower, generated, with every cell resolving.
- Then write gen-1/critique-tools-exam.md: scenarios closed vs planned, ledger measures moved, coverage cells filled, not-yet items added, what was wrong or too timid in this Mission or the Seed, and a proposed rewrite of each.
