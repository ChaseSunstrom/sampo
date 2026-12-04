# Brainstorm — lens: self-modification

- **Exclude Sampo's own state from every map and scan** — FIX — value 4 — effort S — risk low — category: noise
  Why: the map shows `.sampo/research` (2836), `.sampo/tasks` (2418) and `.sampo/archive` (1206) as the biggest folders, so scout reads its own notes as the project. Assumption: finders currently walk them.
  Done when: on a fixture repo with a large `.sampo/`, `fm find` and `fm map` report zero findings or files from it, and a test fails if that exclusion is removed.

- **Self-test the prover before trusting any proof** — FIX — value 5 — effort S — risk low — category: proof integrity
  Why: `sampo task prove` in a lane reported "start tree + 0 test file(s)" and passed a test that was red before the fix (T-3841, T-3842). Initiative's value depends on "prove each", so proof needs a canary.
  Done when: before scout claims a proof it runs a built-in known-red and known-green fixture through the same path. A broken prover makes scout print "proofs disabled: <cause>", and a test shows the canary catches the T-3842 behaviour.

- **Synthesize a deterministic finder from every bug found another way** — FEATURE — value 5 — effort L — risk med — category: self-extension
  Why: the standing rule says detection beyond `fm find` is never hand-written per language, and exam scenarios come from children in languages `fm find` wasn't built for. A miss should turn into a new rule.
  Done when: given a bug a session or exam child found, `sampo scout learn` writes a tree-sitter or regex rule. The rule flags the planted bug, raises zero findings on a 5-repo clean corpus, and lands as a lane with a one-command revert.

- **Keep a precision ledger per finder and per repo, and let thresholds retune** — FEATURE — value 5 — effort M — risk low — category: noise control
  Why: the inversion lens names noise and false alarms as the main failure of unprompted work, and the user already drops stale items ("premise refuted", "premise outdated"). Each finding's fate (fixed, dropped, ignored) is free supervision.
  Done when: `sampo scout stats` shows precision per finder, a finder under a floor for N runs is demoted to "report only", and a test replays a ledger and sees the demotion.

- **Fence what scout may edit about itself** — SECURITY — value 5 — effort M — risk low — category: self-edit safety
  Why: self-modification is only safe if the editable set is small. Assumption: no allowlist exists yet for scout-authored changes.
  Done when: scout edits are limited to its rules, cards, weights and per-repo notes. An attempted edit to Ward, gates or the `sampo`/`fm` entry points is refused and logged, and each permitted edit is its own lane with a revert key.

- **Replay ranking weights against history before adopting a change** — FEATURE — value 4 — effort M — risk low — category: ranking
  Why: `fm find --rank` weights are hand-set, but closed tasks, reverts and later-fix commits show which findings were worth fixing.
  Done when: a proposed weight change is scored on past ranked lists against held outcomes, adopted only if rank correlation improves on held-out repos, and logged with before/after numbers.

- **Plant defects in any repo to score recall per language and bug type, then file the weak cells** — FEATURE — value 5 — effort M — risk med — category: self-exam
  Why: the exam asks for recall per language and per bug type, and `bench guard --mutate` already plants flips. Weak cells should become work for scout itself.
  Done when: `sampo scout selfexam <repo>` plants K defects in a copy, reports recall by class and language with false alarms, and auto-files a task for each class below its bar.

- **Write a stack card for an unknown language by trying commands in a cage** — FEATURE — value 4 — effort M — risk med — category: language-agnostic
  Why: the map has cards for cargo, rust and python only, while the goal is any repo. Assumption: a repo with no card gets no gates or findings.
  Done when: on a Go, Zig or Elixir fixture, scout proposes test, lint and build commands, runs them in a no-network sandbox, and saves a card only if each command exited as expected. The card has a recorded retire-when note.

- **Keep a per-repo scout memory of known noise** — FEATURE — value 4 — effort S — risk low — category: noise control
  Why: generated or vendored dirs, known flaky tests and accepted TODOs get re-flagged on every run.
  Done when: dropping a finding records a repo-local suppression with a reason and an expiry, the same finding doesn't reappear, and `sampo scout noise` lists and clears suppressions.

- **Turn scout's own failed runs into gap tasks** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: when a linter is missing, a timeout hits, or a parser crashes, a scout run quietly returns less. Assumption: these aren't recorded as work.
  Done when: each degraded run writes a typed record naming the skipped check, and a repeated record becomes a task through the existing queue.

- **Induce repo-specific rules from fix history (wild)** — FEATURE — value 4 — effort L — risk med — category: learning
  Why: assumption: a repo's repeated fix shapes (the same missing null check or the same forgotten sibling call) predict its next bug better than generic rules.
  Done when: from 20 or more fix commits scout proposes a rule. Run at the parent of a later fix, the rule would have flagged that fix, and it raises few false positives on the current tree.

- **Run a challenger scout in shadow each week (wild)** — FEATURE — value 4 — effort L — risk med — category: self-improvement
  Why: scout's changes can only be judged by outcomes the scout didn't author, per the standing signals rule.
  Done when: a variant (new rules, prompts or ranking) runs read-only beside the champion on the same repos, and the weekly report compares held fixes per token. The loser is archived with its numbers.

- **Let scout draft a prover when a finding class has none (wild)** — FEATURE — value 3 — effort L — risk med — category: proof
  Why: slow paths and flaky CI can't be proven with a failing unit test, so they stay unproven.
  Done when: for a slow-path finding scout writes a small timing harness, shows a measured before/after in a lane, and the Ward and quarantine gate it before first use.

- **Offer a repo-native scheduled check built from scout's cheapest finders (wild)** — FEATURE — value 3 — effort M — risk med — category: surfaces
  Why: assumption: a repo with no Sampo installed still benefits from the free zero-token finders.
  Done when: scout drafts a CI workflow or git hook in a lane, never pushes it, and a test shows it runs the same finders with no model.

Next question: What is the real weekly false-alarm count that makes the user switch scout off, and does a precision ledger record it?
Next question: Which findings did scout ever get wrong because its own prover or stack card was wrong?
