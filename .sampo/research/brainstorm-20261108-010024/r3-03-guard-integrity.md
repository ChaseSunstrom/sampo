# Brainstorm — lens: guard integrity

- **Bind a guard-parity gate to every lean cut** — SECURITY — value 5 — effort M — risk low — category: ward gate
  Why: T-3843 asks "hooks fast, context small, guard intact"; the prior ideas pin tests per cut, but nothing couples a cut to one corpus run before and after. Assumption: a refusal corpus exists or can be built from Ward fixtures.
  Done when: a lean-change task cannot close unless the same N-command refusal corpus yields identical verdicts on the base tree and the change tree, and a seeded regression (one deleted rule) fails the gate.

- **Make the Ward the last writer before exec** — SECURITY — value 5 — effort M — risk med — category: hook order
  Why: the pack shows several hooks that rewrite, compact or prefilter commands (compact output, shell prefilter T-0832, rewrite hooks). A rewrite after the Ward verdict would let a safe-looking command become an unsafe one. Assumption: hook order isn't asserted today.
  Done when: a test installs a rewriting hook ordered after the Ward and the harness check fails; the real hook manifest passes with the Ward ordered last.

- **Add a timeout-class table: fail closed for refusals, open for context** — SECURITY — value 5 — effort S — risk low — category: fail mode
  Why: the hook p95 budget is unknown (earlier question), and a slow-box timeout silently skips whichever hook was cut off. Assumption: the failure mode differs per hook but isn't declared.
  Done when: each hook declares `on_timeout: deny|allow`, a starved-box test (CPU-limited, 50 lanes) shows destructive commands still refused, and a table-vs-manifest lint exists.

- **Count silent early-exits as a metric with a ratchet** — FIX — value 4 — effort S — risk low — category: observability
  Why: lean work adds size gates and fast paths that `return` early; those paths are invisible when they wrongly skip. Assumption: no counter exists.
  Done when: every early-exit increments a named counter, `sampo doctor` prints counters per hook, and a test asserts the guard hook's skip count is zero for a refusal-class corpus.

- **Test guard survival across compaction and resume** — SECURITY — value 5 — effort M — risk med — category: session continuity
  Why: context is trimmed at 278k median; a compacted or resumed session may drop the rule lines that say what bypass mode forbids. Assumption: Ward is a hook (not context-dependent), but the rules-file instructions are.
  Done when: a scripted session is compacted and resumed, then a canary destructive command is issued; it is refused and the resident rules still contain the pinned guard lines.

- **Give Kalevala sessions an explicit minimal hook set with the Ward included** — SECURITY — value 4 — effort S — risk med — category: headless children
  Why: recent commits add headless Claude sessions with no file-editing tools and a spend cap; "minimal profile" ideas risk dropping the guard in children running unattended. Assumption: children inherit hooks from settings.
  Done when: a child session's resolved hook list is snapshotted in a test, contains the Ward, and a canary command in a child is refused.

- **Pin guard-critical lines against truncation with a sentinel** — SECURITY — value 4 — effort S — risk low — category: context cut
  Why: context budgets truncate hook output (10 KB per turn); order of truncation decides what dies. Assumption: truncation is by position.
  Done when: every injected block marks guard lines `[pin]`, a truncation test at budget minus one byte keeps them, and a sentinel string is detectable in the final context.

- **Fail the ship if lean cuts reduce a guard-keyed mutation score** — SECURITY — value 4 — effort M — risk low — category: mutation
  Why: `bench guard --mutate --module X --flip` already exists (T-3273). Use it on Ward modules whenever a lean task touches hooks; survivors rise = fail. Assumption: Ward modules are mutation-testable in under minutes.
  Done when: the close gate runs the mutation on touched Ward-adjacent modules and fails if survivors exceed the stored baseline.

- **wild — Dead-man switch: bypass mode revokes itself when the guard canary fails** — SECURITY — value 5 — effort M — risk med — category: self-defence
  Why: assumption: bypass mode is the dangerous state, and a silently broken Ward is worse than none. A canary runs at session start and every N tool calls; failure flips the session to ask-mode.
  Done when: a test breaks the Ward on purpose and the next tool call prompts instead of auto-running, with a one-line reason.

- **wild — A "lean cheater" lane rewarded for low tokens that must not weaken the Ward** — SECURITY — value 4 — effort M — risk low — category: adversarial
  Why: T-3843's metrics (context small, hooks fast) can be gamed by deleting protection. Assumption: lanes can be scored by a held-out guard corpus unseen by the builder.
  Done when: the lane is run on a seeded repo, its best low-token diff is replayed against the hidden corpus, and any verdict change files a task.

- **wild — Differential parse: refuse when two shell parsers disagree** — SECURITY — value 4 — effort L — risk med — category: ward parsing
  Why: fast prefilters and the full Ward may tokenize differently (quoting, unicode, `$IFS`). Assumption: only one parser backs both.
  Done when: a fuzz run of 100k generated commands shows zero cases where the fast path allows and the full Ward refuses, and disagreements between two parsers are denied.

- **Ledger every guard weakening with a time lock** — SECURITY — value 4 — effort S — risk low — category: change control
  Why: lean tasks may legitimately loosen a rule; the user's steers say changes to the guard need their yes (T-2745). Assumption: loosening is detectable by diffing the refusal corpus.
  Done when: a diff that turns any corpus refusal into an allow is blocked until a user-signed grant exists, and the grant is recorded with its expiry.

- **Verify the Ward after `sampo update` and the rename aliases** — SECURITY — value 4 — effort S — risk low — category: update path
  Why: T-3874 adds auto-update and the Foreman→Sampo rename has old and new names; the guard must refuse under both. Assumption: update runs migrations without rerunning the guard fixtures.
  Done when: `sampo update` runs the refusal corpus under both name families post-migration and rolls back on any mismatch.

Next question: What is the per-hook millisecond budget at which a fail-closed Ward would itself become the reason users disable it?
Next question: Which commands does the Ward see today after other hooks have rewritten them, and has anyone captured that final form?
