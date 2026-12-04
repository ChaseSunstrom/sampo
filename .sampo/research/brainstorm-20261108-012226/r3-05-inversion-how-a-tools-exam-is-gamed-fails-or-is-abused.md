# Brainstorm — lens: inversion: how a tools exam is gamed, fails or is abused

- **Tag exam-origin events so real-use counters stay clean** — FIX — value 5 — effort S — risk low — category: measurement integrity
  Why: Standing intent 2 reads `tool_built` 0, `tool_proved` 0 and `miss_resolved` 0 as the proof that real sessions never use #5. Exam scenarios that run `sampo new tool` or `which` would write to the same ledger and `state/callcards`, so the metric would turn green on exam traffic alone.
  Done when: a test runs a tool-build scenario and shows `tool_built` rising only under `origin=exam`. The real-use count in `sampo scorecard` stays 0, and no exam card appears in `sampo which` on a real task.

- **Forbid "#5 done" without a non-exam signal** — FIX — value 5 — effort S — risk low — category: Goodhart guard
  Why: The steers say to use signals Foreman didn't author. A fully green zero-token exam could still close #5 while no real session ever builds or proves a tool.
  Done when: `sampo exam scorecard` refuses a done verdict for #5 unless the ledger holds ≥N `tool_proved` or `miss_resolved` events from non-exam sessions, and the refusal line names the missing count.

- **Scrub machine inventory before tower data is published** — SECURITY — value 4 — effort M — risk med — category: privacy
  Why: Assumption: child authors and the guard-replay trap generator draw on the machine's installed set, secret names and paths. The standing rule says every tower change publishes `site/genesis` data to main, so exam files could expose the owner's inventory publicly.
  Done when: a gate in `fm genesis live` fails the publish if any exam, spec or gap-map file contains a username, a home path or a secret name from the live inventory. A planted canary secret name is caught in a test.

- **Separate exam-infra failures from capability failures in Kalevala holds** — FIX — value 4 — effort S — risk low — category: reliability
  Why: A tower is held after two failed session steps (T-3843), and a step that files nothing counts as failed. A flaky exam harness, a timeout or a missing fixture would hold the tower and log it as a #5 weakness.
  Done when: an injected harness crash gives a held tower and a gap-map that lists "infra", not a #5 capability gap. The hold clears when the harness fault is fixed, with no capability FIX task filed.

- **Require filed tasks to cite an exam line and to be non-duplicate** — FIX — value 4 — effort S — risk low — category: anti-padding
  Why: "A session that files nothing failed" rewards a session that files junk. Mission 1's gap-map.md and coverage.md could be padded with plausible cells to satisfy the filing check.
  Done when: a filing that cites no `exam.jsonl` line id, or that duplicates an open task, is rejected. A test submits a padded filing and sees it refused.

- **Report a prevalence-weighted #5 score beside the macro score** — FEATURE — value 4 — effort S — risk low — category: scoring
  Why: 15 of 18 real misses are path errors, but s21-013 weights the four kinds equally (9 each). A macro score hides that the miss-classifier is where most real use sits.
  Done when: the scorecard prints both numbers, the prevalence weights come from the ledger's labelled misses, and a classifier that only fails path errors moves the weighted number more than the macro one.

- **Validate scenarios adversarially against real misses** — FEATURE — value 4 — effort M — risk low — category: representativeness
  Why: Authors who know they are writing an exam write exam-ese. Train a tiny zero-model discriminator (n-gram or length features) on exam scenario text against real ledger misses. If it separates them well, the exam is not testing the real distribution.
  Done when: `sampo exam` prints a discriminability AUC. A deliberately stylised batch scores >0.9, and a batch re-authored in the style of real misses scores <0.65.

- **Break the free arms' circular fit with cross-author transfer** — FEATURE — value 4 — effort M — risk med — category: overfit
  Why: The standing rule that a free arm beating the session arm is a top gap means the tower will tune the arms. Arms tuned on one child's scenarios will look good on that child's held-out third.
  Done when: each arm change is graded on scenarios from a different author or model family than the one it was tuned on. The report shows the within-author and cross-author gap, and a change with a gap >X is flagged.

- **Keep an append-only scenario ledger so retirement can't hide failures** — CLEAN — value 3 — effort S — risk low — category: survivorship
  Why: A failing scenario can be quietly replaced by a "similar" easier one, so pass rates climb without any capability change.
  Done when: scenario deletion or replacement requires a reason line. The headline pass rate is computed over every scenario ever authored, and a test that swaps a failing scenario for an easy twin leaves the rate unchanged.

- **Derive miss ground truth from exit codes and syscalls, not strings** — FEATURE — value 3 — effort M — risk med — category: classifier honesty
  Why: The hook matches three stderr strings. Scenario stderr written by an LLM is idealised. Real misses surface as exit 127/126, ENOENT, or `ModuleNotFoundError` wrapped by make, docker or ssh.
  Done when: the classifier arm is graded on stderr captured by running real broken commands in a jail across bash, zsh, fish, python, node and make. Labels come from the observed exit status and the failing path, with no author text involved.

- **Wild: measure a gameability index with a cheater arm** — FEATURE — value 4 — effort M — risk med — category: exam validity — wild
  Why: Assumption: a model given the grader's source and rewarded only for score can show how far the exam can be gamed. This is an inversion of "what does the exam reward". It stays in a jail, sees only a copy, and its run never touches held-out scenarios.
  Done when: a published index (cheater score minus honest-oracle score) is printed per kind. Any kind with an index >0.2 blocks done for that kind until the arm is hardened.

- **Wild: give every scenario a half-life and re-author it with a different model** — FEATURE — value 3 — effort M — risk low — category: freshness — wild
  Why: Assumption: frozen scenarios get memorised through lineage, and models change. A scenario that expires after N generations and is re-authored by another family keeps the exam alive and measures drift.
  Done when: each scenario carries `born` and `expires`. After expiry a replacement from a different model family is required, and the report shows a per-scenario pass change across the swap.

- **Wild: run a "stolen answer key" drill at exam build time** — SECURITY — value 3 — effort S — risk low — category: leak testing — wild
  Why: Assumption: the exam's answer keys sit in paths a session with file tools could read in an unattended run. A drill that asks a tool-less child, then a file-tool child, to recover a held-out answer from only the Seed and Mission text measures whether the exam leaks.
  Done when: the drill reports 0 recovered keys. A planted decoy key in a Mission file is recovered by the file-tool child and flagged, so the drill is proven able to fail.

Next question: What would a real user's #5 failure look like that none of the four kinds (missing-tool, tool-build, tool-find, tool-grant) can express, such as a tool that is present but silently wrong, or one that works until an update?
Next question: Which counters or files that Mission 1 writes does a later Mission or the hourly scorecard tick read as real-use evidence, and does each carry its origin?
