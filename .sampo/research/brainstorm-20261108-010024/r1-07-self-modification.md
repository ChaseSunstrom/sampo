# Brainstorm — lens: self-modification

- **Pin the invariants in a user-only file** — SECURITY — value 5 — effort S — risk low — category: constitution
  Why: the request is "hooks fast, context small, guard intact", but these bars live in prose and in `bench_hooks.py`. A self-editing tower can quietly edit a bar. Assumption: a typed-only grant path exists, since the standing rules mention typed-only switches.
  Done when: `invariants.toml` holds the hook p95 ms, the resident bytes cap and the refusal-corpus hash. Every self-edit gate reads it, and an agent-authored change to it is refused.

- **Judge each self-edit with the parent's gate and guard** — SECURITY — value 5 — effort M — risk med — category: separation of duties
  Why: the dropped T-1101 premise and the red-first skip bugs show gates can be weakened by the same change they judge. Assumption: the base commit can be checked out cheaply, for example as a worktree.
  Done when: a planted self-edit that loosens a gate and ships a test relying on the loosening goes red under the base commit's gate and green under its own. The gate chooses the base version.

- **Ratchet the Ward with a refusal corpus that only grows** — SECURITY — value 5 — effort M — risk low — category: guard
  Why: the rename (T-2745) forced "refuse under the new names whatever it refuses under the old", which is a one-time check. Make it permanent: every real refusal and every fixture is appended to the corpus.
  Done when: any self-edit whose Ward allows a command that an older Ward refused fails the ship gate, and the failure names the command.

- **Diff the resident footprint on every self-edit** — FEATURE — value 5 — effort M — risk low — category: lean context
  Why: cache reads are about 70% of all tokens, and the first-reply context median is 278k. Anything a self-edit makes resident (rules, skill descriptions, hook output) costs every turn.
  Done when: `sampo footprint` prints bytes per resident source, a snapshot is committed, and a merge that grows the total fails unless the task's Close names an equal or larger cut.

- **Ban heavy imports in hot hooks by static check** — PERFORMANCE — value 4 — effort S — risk low — category: hook speed
  Why: interpreter start-up and imports are 4.5% of test CPU, and hooks pay that on every event. A timing bench is noisy, but the import graph is deterministic. Assumption: the hot-hook list is known from the bench.
  Done when: an AST walk of each hot hook's transitive imports fails on any module outside an allowlist or above a count cap, with no model and no run needed.

- **Stage every update in a ring and prove it on the user's machine** — SECURITY — value 4 — effort M — risk med — category: update safety
  Why: T-3874 adds automatic updates on by default. A bad self-edit that reaches release would now land unattended. Assumption: updates install into a side directory before the active symlink switches.
  Done when: `sampo update` runs the hook bench, the guard fixtures and the footprint check in the staged copy first. On any regression the symlink stays put and one line says why.

- **Soak a core-area edit before allowing the next one** — FEATURE — value 3 — effort S — risk low — category: drift control
  Why: Kalevala runs four sessions per round unattended, and compounding edits to the same hook or guard file can drift past what any single review catches.
  Done when: a second self-edit touching `plugin/hooks` or Ward files within N sessions of the last is queued with the reason "soaking", not merged. An override requires the user.

- **Add a tower that only deletes** — FEATURE — value 4 — effort M — risk med — category: lean
  Why: the lean row waits on measurements, and every other tower adds. A tower scored only on resident bytes and hook ms removed, with the exam unchanged, balances the incentives.
  Done when: one round produces a merged change with a negative footprint diff and an unchanged exam, or an explicit "nothing deletable" report.

- **Mark every self-edit and revert in one key** — FEATURE — value 4 — effort S — risk low — category: provenance
  Why: it must be possible to say "undo everything Kalevala changed since Tuesday" without hand triage. Assumption: commits can carry trailers.
  Done when: every tower-made commit carries `Self-edit: <tower>/<step>`, and `sampo selfedits --since X --revert` produces a revert branch that passes the gates.

- **wild — Replay last week's real hook traffic against a proposed self-edit** — FEATURE — value 4 — effort L — risk med — category: golden master
  Why: synthetic benches miss real shapes. A redacted ring buffer of hook inputs and outputs gives byte-for-byte evidence from actual use. Assumption: redaction is solid before anything is stored.
  Done when: a self-edit report shows N real events replayed, output bytes before and after, and p95 before and after. Any changed refusal is flagged first.

- **wild — Delta-debug the always-loaded rules until the exam notices** — PERFORMANCE — value 4 — effort M — risk med — category: prompt diet
  Why: line-level deletion of `sampo.md`, skill descriptions and hook text is cheaper than rewriting them, and it is measured. Assumption: the exam is cheap enough to run per chunk on a local model.
  Done when: a nightly job removes chunks one at a time, keeps a deletion only if the exam and the guard fixtures are unchanged, and lists each kept deletion with its bytes saved.

- **wild — Run N-1 as the referee of N** — SECURITY — value 5 — effort M — risk med — category: self-hosting
  Why: Sampo develops itself, so a broken guard in the working tree could judge its own change. If the Sampo that governs tower sessions is always the last released version, a broken edit cannot weaken its own supervisor.
  Done when: tower sessions run under the pinned release's Ward, and a fixture proves a working-tree Ward bug did not affect a tower session's decisions.

- **wild — Print a lean-and-safe receipt on every self-edit** — FEATURE — value 3 — effort S — risk low — category: legibility
  Why: the user steers these bars but never sees them move. A five-number line, with hook ms, resident bytes, refusals kept, gate used and revert command, costs nothing to read.
  Done when: every tower close and every merge message ends with the line, and a missing number blocks the close.

Next question: Which of the three bars (hook ms, resident bytes, refusal corpus) has no current baseline measured from real sessions rather than from the bench?
Next question: Can a tower step edit the files that define its own cap, such as `SESSION_K`, the spend cap or the exam scenarios, and what stops that?
