# Brainstorm — lens: user value

- **Answer "can I ship today?" with a proof-backed verdict** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: assumption: the question a user asks of an unknown repo is "is it safe to release", not "list your findings". Map, find, prove and CI-flake triage already exist as parts, but nothing combines them into a single answer.
  Done when: `sampo scout --ship` on a planted-defect repo prints GO/NO-GO with each blocker linked to a failing test or repro, and a clean repo prints GO with zero blockers.

- **Scout only the diff before push** — FEATURE — value 5 — effort M — risk low — category: user value
  Why: the pack's ideas all scan whole repos. A user gets the most value from bugs in the lines they just wrote, which `fm graph blast` and the existing diff-scoped tooling can bound cheaply. Assumption: a pre-push hook is acceptable if it is local and under a time budget.
  Done when: a seeded off-by-one in a staged diff is flagged with a failing test in under 60 s, and untouched files produce no findings.

- **Imitate house style from merged PRs** — FEATURE — value 4 — effort M — risk low — category: fix quality
  Why: assumption: fixes get discarded when they look foreign. Mine the last N merged PRs and commits for message format, test placement, lint rules and typical diff size, then require lane fixes to conform.
  Done when: on a fixture repo with a distinctive convention, the generated fix commit matches its message pattern and test location, checked by a script.

- **Weight findings toward the repo's active front** — FEATURE — value 4 — effort S — risk low — category: ranking
  Why: assumption: a bug in a module untouched for two years matters less than one in the code being changed this fortnight. Churn is already computed (`sampo hotfn`), but the ranker doesn't use recency of direction.
  Done when: two equal-severity planted bugs, one in a recently active directory and one in a dormant one, rank in that order.

- **Remove dead code, with proof** — FEATURE — value 4 — effort M — risk med — category: repo health
  Why: assumption: a smaller repo is a tangible, reviewable win. Combine reachability, coverage and the repo's own tests, and propose a deletion only if the full suite stays green and nothing references the symbol, including by string.
  Done when: a planted unused function and a decoy that is reflectively called give exactly one deletion proposal, with before and after suite results attached.

- **Upgrade rotten dependencies behind generated characterization tests** — FEATURE — value 4 — effort L — risk med — category: dependencies
  Why: the mission names "rotten deps", but a bare bump proves little in a repo with weak tests. Generate tests that pin current behaviour at the call sites, bump on a lane, and show the lockfile diff and results.
  Done when: a planted breaking-change bump is rejected because a characterization test goes red, and a safe bump yields a green lane.

- **Split each fix into reviewable atomic commits with a size and risk badge** — FEATURE — value 3 — effort S — risk low — category: reviewability
  Why: assumption: a 400-line "fix" is declined even when it is correct. Reviewability is part of the user's value, and it costs little.
  Done when: every initiative lane yields a test-first commit and a fix commit, each labelled with a line count and a blast-radius tier.

- **Spend a three-question budget on the user's knowledge** — FEATURE — value 3 — effort S — risk low — category: ranking
  Why: assumption: one cheap answer ("is `legacy/` going away?") prunes dozens of findings. This differs from "remember dismissals" because it asks before the noise exists. Questions should be batched and skippable, and never block work.
  Done when: a scan of a fixture with a deprecated directory asks at most 3 questions, and the answers remove the matching findings from the next ranking.

- **Write a rotation runbook for every secret found** — FEATURE — value 3 — effort S — risk low — category: security
  Why: the pack stores secrets as location and hash only, which protects the secret but gives the user nothing to act on. Add the provider, the history range, a rotate-then-purge checklist, and a never-print guarantee.
  Done when: a planted fake AWS key yields a runbook naming the provider and commit range, and the key text appears nowhere in output or state.

- **Report time-to-first-proven-finding as the headline number** — FEATURE — value 3 — effort S — risk low — category: measurement
  Why: assumption: first-hour value decides whether the user keeps Initiative on. Measuring per repo and per language shows whether the language-agnostic claim holds in practice.
  Done when: each scout run records wall time and tokens to the first proven finding, and the run summary prints them.

- **wild — Vacation mode: keep main green while the user is away** — FEATURE — value 4 — effort L — risk med — category: autonomy
  Why: wild. The user states a return date. Initiative quarantines flakes, lands only proven-safe dependency bumps and fixes on lanes, and leaves a receipt of what it did, with one undo per action. Assumption: the existing night and lane machinery can bound this.
  Done when: over a simulated week on a fixture repo, main stays green, every action has a working undo, and the return summary lists each action.

- **wild — Due-diligence mode for a repo the user hasn't adopted yet** — FEATURE — value 4 — effort M — risk low — category: user value
  Why: wild. Run the same pass read-only on a cloned third-party repo, before adopting a library or joining a team, and output a proof-backed report covering failing tests, licences, abandoned deps, secrets and bus factor. Assumption: the sandboxed scan is safe against hostile repo text, as the pack already requires.
  Done when: on a planted repo it produces a report where each risk has a reproduction, and the original clone is byte-identical afterwards.

- **wild — Draft upstream bug reports and patches for bugs found in dependencies** — FEATURE — value 3 — effort L — risk med — category: ecosystem
  Why: wild. When a proven failure traces into vendored or installed dependency code, write a minimal repro and a draft issue, kept local, with nothing sent without an explicit setting.
  Done when: a planted bug in a vendored library yields a standalone repro script that fails against the library alone, plus a draft file, with no network call made.

Next question: What does a first-time user actually do with the output (merge, copy a patch, ignore it), and which of those three can the ranker observe without surveillance?
Next question: Which repos have a scout run that found nothing, and was the repo clean or was the scout blind there?
