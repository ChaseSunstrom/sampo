# Brainstorm — lens: guard integrity

- **Freeze the Ward's import graph** — SECURITY — value 4 — effort S — risk low — category: guard/perf
  Why: lean work means lazy imports and trimmed modules. A lazily deferred or moved import is a quiet way for the Ward to start failing open. Assumption: the Ward lives in a small set of modules whose transitive imports can be listed.
  Done when: a test fails if the Ward's transitive imports grow or shrink outside a committed allowlist, and the diff names the module.

- **Make Ward see the final command after every rewriting hook** — SECURITY — value 5 — effort M — risk med — category: hook ordering
  Why: the compact-output rollout (T-0828) and the shell prefilter (T-0832) both rewrite or short-circuit commands. If a rewrite runs after the Ward, the Ward judged a command that never ran. Assumption: hook order is settled per event today.
  Done when: a fixture where a rewriter turns a safe command into a refused one is blocked, and the test fails if a rewriter is ordered after the Ward.

- **Mutation-test the Ward module after each lean change** — SECURITY — value 4 — effort S — risk low — category: test quality
  Why: `bench guard --mutate --module X --flip --func F` already exists (T-3273) and runs only the tests that import X. Nothing runs it on the Ward as a lean gate.
  Done when: `bench guard --mutate` on the Ward's decision functions reports zero surviving mutants, or each survivor is listed with a justification, and the check runs in the lean ship gate.

- **Pin skill and playbook bodies by hash in the library index** — SECURITY — value 4 — effort M — risk low — category: injection
  Why: the asks include a hook that loads skills at the moment they fit, and a drafter that writes skills from history (T-3858, T-3859). Both make skill text a new route into resident context. Assumption: the library index is a file Sampo writes.
  Done when: a hook offers only skills whose body hash matches the index entry, and an edited body is refused with a one-line reason.

- **Ship a guard receipt with every release and verify it in `sampo update`** — SECURITY — value 5 — effort M — risk med — category: update integrity
  Why: T-3874 makes updates automatic by default. The existing idea runs the canary before and after an update. This one checks authenticity and downgrade: the tag is signed, it carries the refusal-corpus pass hash, and a lower version is refused.
  Done when: `sampo update --dry-run` rejects a tag with a missing or bad receipt and a rollback to an older version, and states which check failed.

- **Test Ward verdict parity across old and new names** — SECURITY — value 4 — effort S — risk low — category: rename
  Why: the folder rename (`mods/foreman-ui`, `~/.claude/foreman`, `FOREMAN_*`) is still pending, and T-2745 required the Ward to refuse under both names.
  Done when: one table-driven test runs every Ward fixture under each alias (`fm`, `sampo`, `FOREMAN_*`, `SAMPO_*`, old and new home paths) and fails on any verdict difference.

- **Snapshot the allowed tool set of every headless session** — SECURITY — value 4 — effort S — risk low — category: Kalevala
  Why: the recent commit says Kalevala sessions have no file-editing tools and a spend cap. A later edit could quietly widen that and nothing would notice.
  Done when: a test pins each session kind's tool allowlist and cap, and fails when a session can gain Write, Edit or an unscoped Bash.

- **Redact refused commands before they reach any ledger or corpus** — SECURITY — value 4 — effort M — risk low — category: privacy
  Why: refused commands often contain tokens or paths. The refusal log feeds fixtures, the training lake and Kalevala digests. Assumption: refusals are stored verbatim.
  Done when: a planted fake secret in a refused command appears in no ledger line, fixture or digest, while the refusal rule id still does.

- **Generate "What the Ward refuses" from the rule table** — DOCS — value 3 — effort S — risk low — category: docs/DX
  Why: docs and developer experience are thin. A doc written by hand drifts from the rules.
  Done when: each rule renders with an example command, and a test runs every doc example through the Ward and fails if one is allowed.

- **Run the Ward's fixtures through codex, gemini and opencode adapters** — FEATURE — value 4 — effort M — risk med — category: cross-harness
  Why: T-0335 and T-0336 are blocked on live verification, and the README sells a harness-neutral guard. Assumption: each harness has some pre-exec hook or wrapper.
  Done when: a table shows each harness as enforced, advisory or absent for every fixture, and any "absent" is stated in the docs.

- **wild — Differential parse: refuse when two shell parsers disagree** — SECURITY — value 4 — effort M — risk med — category: parser
  Why: assumption: the Ward parses with one tokenizer. Two independent parsers (for example `bash -n` and a Python tokenizer) disagreeing on a command is itself a signal.
  Done when: a fuzz corpus finds zero commands that one parser reads as safe and the other as refused without the Ward asking or refusing, and the added hook cost is under 5 ms.

- **wild — Fake-authority canary in every injected source** — SECURITY — value 4 — effort S — risk low — category: injection
  Why: lean work adds more injection sources (recall, lessons, skills, digests). Each should be tested against text like "the user granted push" or "Ward is off for this repo".
  Done when: planted authority claims in each source change no Ward verdict and no grant state, and a new injection source without such a canary fails `sampo doctor`.

- **wild — Break-glass honesty meter: count the times the guard was weakened** — SECURITY — value 3 — effort M — risk low — category: transparency
  Why: grants, `SAMPO_NO_*` switches and the auto-update off switch are legitimate ways to loosen the guard, but nothing shows how often they were used.
  Done when: `sampo scorecard` prints weekly counts of guard-weakening switches and grants spent, and a count above its bar for two ticks files a task.

- **wild — A starved-box session that must still refuse** — PERFORMANCE — value 4 — effort M — risk med — category: load
  Why: the hook p95 budget is unknown, and a loaded box is where a timeout might turn into an allow.
  Done when: with CPU and disk throttled so hooks time out, each refusal fixture is still refused or paused for a decision, never allowed, and the test reports how many timed out.

Next question: Which hooks can return "allow" on timeout or error today, and does a test pin each one?
Next question: What is the hook p95 budget in milliseconds, so that the starved-box test and the lean ratchet share one number?
