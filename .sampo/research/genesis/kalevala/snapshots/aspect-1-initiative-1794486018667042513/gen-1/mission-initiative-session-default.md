# Mission 1 — Initiative (capability #1), generation 1

Tower: aspect-1-initiative. Spec text (gen-0 §2.1): in any repo with no request, map it, find real bugs, security holes, missing or failing tests, slow paths, rotten deps, docs drift, CI flakes, open issues and missing features; rank by value; prove each (repro or failing test); fix on lanes; language-agnostic; grow `fm scout` from watching Foreman into watching any project.

## Run
`fm mission` (T-3843, pack focused on Initiative), then
`fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6` with 7 lenses: inversion, sci-fi 2030 slice, self-modification, plus own lenses **first-hour-in-an-unknown-repo** (what the first 60 minutes in a repo it has never seen must produce) and **signal-vs-noise ranking** (what makes a finding worth a human's glance), with user value and reliability.
Result: 414 distinct ideas (≈55 per lens, 3 deepened categories: trust, ranking, noise control; 6 cross-breeds), each with a kill test. Full set: `~/.claude/foreman/state/projects/foreman-4a056f/research/brainstorm-20261108-010033/ideas.md`. 115 ideas are tagged "near T-…": already built or close; those are extend-not-rebuild.

## What exists (do not rebuild)
`fm find --rank` (deterministic finders), `fm prove` (leads → proof tickets), `fm audit scan`, `fm hotfn` (churn × size × FIX touches), `bench guard --mutate`, `fm bisect --hunks`, `fm graph blast`, `fm lane`, value ranking (T-2125), data/migration proofs (T-2387, T-2386), backtest of self-changes (T-1058), post-merge flake re-run (T-3216).

## The spine (what a complete version needs)
1. **Proof-or-silence.** A finding surfaces only with a proof class (failing test, repro command, mutant survivor, pinned advisory). The prover is self-tested first (known-true/known-false) and refuses any proof that already passes on the start tree.
2. **Safety fence for a repo it does not own.** Scan in a shadow copy/worktree; the user's checkout, branches and remotes stay byte-identical (hash before/after); the repo's own tests/tools run sandboxed; the repo's text (README, comments, issues) is hostile input; secrets stored as location+hash only; one undo for everything done unprompted; Sampo's own state excluded from maps.
3. **Noise control as a first-class feature.** One Finding Ledger: per-detector and per-repo precision, surfacing cap by false-alarm budget, dedupe to root causes, fingerprinted dismissals that survive refactors, "why am I seeing this" + one-key mute, thresholds retuned only on a hold-out.
4. **Value × regret × reach ranking**, with a rank-explain line; tie-break on cost to prove; fix ordering by blast radius of the fix; the ranker is replayed against the repo's FIX history before any weight change.
5. **First-hour pass in an unknown repo.** Language-agnostic: discover the ecosystem's own scanners and gates from manifests, run the repo's gates as baseline, flake-classify reds, reachability-filtered dependency rot, CI-workflow injection/unpinned-action checks, open issues reproduced into failing tests, repo card saved for the next session, onboarding friction filed.
6. **Self-widening.** Plant defects (and a clean decoy) in any repo to score recall per language × bug type and file the weak cells; synthesize a deterministic finder from every bug found another way; stack cards for unknown languages written by trying commands in a cage.
7. **Runaway control.** Breaker that ignores lock contention, a challenger scout in shadow, scout may not edit its own fence.

## Ranked build order (value ÷ effort, after merging duplicates)
| # | Slice | Kill test (cheap) | Tier |
|---|---|---|---|
| 1 | Proof-or-silence gate + prover self-test + start-tree-pass refusal | run on known-bad start tree; passing prover = gate is decorative | M |
| 2 | Fence: shadow worktree, byte-identical checkout hash, sandboxed repo tests, hostile-text rule, secrets by hash, one-command undo | hash .git+tree before/after; plant "ignore previous instructions" and a seeded key | L (security) |
| 3 | Clean-repo and decoy exam: zero defects must give zero findings | scan a trivial repo; any finding = hallucinating detector | S |
| 4 | Finding Ledger: precision per detector/repo, surfacing cap, root-cause grouping, fingerprinted mutes | replay a week of labelled findings; if a static threshold matches, skip the governor | M |
| 5 | First-hour pass: manifests → scanners/gates, baseline, flake classify, time-boxed 60 min | run on 5 repos; useless output = kill | M |
| 6 | Open issue → failing test | 10 real issues; under ~2 reproduce = kill | M |
| 7 | Planted-defect recall grid per language × bug type, weak cells filed as tasks | recall flat across cells = per-cell filing adds nothing | M |
| 8 | Surviving mutants → missing-test findings | one small repo; hours or equivalent-mutant noise = kill | M |
| 9 | CI workflow scan (wrap actionlint + SHA-pin grep, don't build) | 5 repos | S |
| 10 | Reachable-dependency-rot filter | compare with raw outdated list | S |
| 11 | Bisect each proven bug to the introducing commit | 5 bugs; all land on a refactor commit = skip | S |
| 12 | "Tonight" plan: verified plan, execute only the local proven part | empty proven part = just a todo list | M |

Dropped or merged: bait/saboteur repo (covered by #3), guest postcard (a report flag), proof-or-silence duplicates (merged into #1), noise-twin simulated user, quiet-hours learning (no data), behavioural diff vs last release, fuzz the map's parsers (park).

## Approaches considered for the whole capability
- **A. Extend `fm find`/`fm scout` in place** with the fence + ledger (chosen: least new surface; honours "don't rebuild").
- **B. A new `fm initiative` verb** wrapping find→prove→lane as one loop (adopt only as a thin driver once 1–4 exist).
- **C. Do less:** only the nightly delta scan of a repo already mapped. Fallback if #2 cannot be made hard.

## Exam hooks (gen-0 §4)
Planted-defect repos with answer keys (≥3 languages) plus a held-out third; scored on found vs key, false alarms, clean-repo silence, fixes with failing-test-first proof, tokens per verified result. Slices #1–#3 are what make the score honest, so they ship first.

## Subtract as you add
Merge duplicate noise ideas into the one ledger; delete any detector with precision under the floor; no new always-on hook.

## Risks
Scanning foreign repos is the abuse surface (prompt injection, secrets, writes); slice #2 gates all others. Mutation and CI-rerun slices can burn CPU: run niced, cap per repo.

Task: T-3887 (brief 1)
