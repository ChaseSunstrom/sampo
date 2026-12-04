# Brainstorm — lens: self-modification

- **Make a crashing guard hook deny, and compile-check hot files on write** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: assumption: Claude Code treats a hook exit other than 2 (traceback, ImportError, SyntaxError) as a non-blocking error, so a self-edit that breaks a Ward import fails open in bypass mode. The pack has "hook self-bait at start" and "fail closed on timeout", but nothing for a crash mid-session.
  Done when: a test injects `raise`, a SyntaxError and a missing import into the Ward module; each makes the PreToolUse hook exit 2 on a dangerous-command fixture, and `py_compile` of every hook-reachable file runs at self-edit write time.

- **Pin each session to an immutable hook generation** — FIX — value 4 — effort M — risk med — category: self-edit safety
  Why: lanes merge into the same tree the hooks run from. The pack shows sessions and the live server serving stale code (sampo-live.service, parlor's session). The inverse also needs handling: a hook can read a half-merged tree. Staging and canary rings are already listed, but nothing gives each session one consistent generation.
  Done when: a session started on generation G keeps running G's hooks while a merge lands. A stress test (merge loop plus 200 hook calls) shows zero mixed-version or torn-import errors, and `sampo doctor` names the session's generation.

- **Trace the guard's read-set and fail closed when an input is missing** — SECURITY — value 4 — effort S — risk low — category: guard
  Why: the folder renames in the pack (plugin/rules/foreman.md→sampo.md, ~/.claude/foreman→sampo, plugin ids) move files that hooks read. A missing file that the Ward treats as "no rule" is a silent loosening.
  Done when: a bench run records every path the Ward and hooks open into a checked-in manifest. A test deleting any listed file makes the hook deny or print a loud degraded line, never allow silently.

- **Diff the capabilities a self-edit adds, by AST** — SECURITY — value 4 — effort M — risk low — category: review
  Why: assumption: cold reads judge intent, not new reach. An AST pass can list new `subprocess`, `socket`/`urllib`, `os.environ` reads, writes outside the state dir, `eval`/`exec` and new hook registrations.
  Done when: each self-edit's close shows "adds: 0 network, 1 subprocess, 0 new env". Any unlisted addition not named in the brief's Done-when fails the close, and a fixture that adds `urllib` to a hook is caught.

- **Budget the merge train as a whole, with per-lane attribution** — PERFORMANCE — value 4 — effort M — risk med — category: lean
  Why: priority trains merge many lanes at once. Two individually lean edits can together push resident bytes or hook p95 over the bar, and per-branch gates can't see it. The user's request is lean context and fast hooks, and bench_hooks is already a gate.
  Done when: the train gate measures resident bytes and hook p95 on the combined tree. On overshoot it names which lane's marginal cost crossed the line and requeues only that lane.

- **Round-trip every state migration against a copy of the real state** — FIX — value 4 — effort M — risk med — category: update
  Why: T-3874 auto-update runs migrations on users' machines, and a failed canary needs a rollback. Without a down-migration, a revert leaves state the old code can't read.
  Done when: for each migration, up then down on a snapshot of `~/.claude/sampo` yields an identical state hash, and `sampo update` refuses a release with no tested down path.

- **Split a frozen hot-path kernel from tower-editable data** — CLEAN — value 4 — effort L — risk med — category: architecture
  Why: Kalevala and the tower edit anything, including hook code. If the dispatcher, Ward matcher and size gates are one small frozen kernel (user-only edits) and everything else is data tables, self-modification mostly stops touching the code that decides safety and speed.
  Done when: the kernel is under a stated line count, hash-pinned, and a tower task that edits it is refused. A data-only edit (new Ward pattern, gate threshold) goes through the normal train.

- **Lock a hook wiring file with a per-entry budget** — SECURITY — value 4 — effort S — risk low — category: lean
  Why: a self-edit that widens a matcher (Bash→*) or adds an event is a lean regression and may change what is guarded. Each entry could carry its measured ms and bytes.
  Done when: hooks.json has a lockfile hash. Widening a matcher or adding an entry without a user grant fails the gate, and each entry's last-measured ms is shown in `sampo hooks`.

- **Anchor steer compaction to the user's verbatim words, with a drift check** — FEATURE — value 4 — effort M — risk med — category: context
  Why: the digest and steers are already cut ("…", first eight items), and the user asked for lean context. Compacting the steers risks changing their meaning, including safety ones like Ward-first and no-push-without-fm-ship.
  Done when: each compacted steer keeps a pointer to its original. A cold model given only the original and the compact form must reproduce each MUST/NEVER, and a deliberately weakened compaction fails.

- **Keep lean cuts and guard edits in separate tasks** — CLEAN — value 3 — effort S — risk low — category: process
  Why: the request pairs #12 (lean) with #6 (guard intact). A task that does both can hide a guard loosening inside a "cut" diff, and entangles the ratchets.
  Done when: the close refuses a diff touching both resident-context files and guard-adjacent files, with a one-line reason and a split suggestion.

- **Cap guard-adjacent diffs and auto-split them** — SECURITY — value 3 — effort S — risk low — category: review
  Why: assumption: cold reads degrade on big diffs. A fixed cap keeps each guard-touching change readable by Haiku and Sonnet.
  Done when: a guard-adjacent diff over N lines is refused with a split plan, and the cold-read pass rate on planted bugs holds at the cap.

- **Find revert rot nightly** — FEATURE — value 3 — effort S — risk low — category: rollback
  Why: "revert in one key" decays as later merges stack on top. Trial-reverting the last 50 self-edits in a scratch worktree shows which have become unrevertable.
  Done when: a nightly list shows each self-edit as clean-revert or conflicting, and a conflicting guard or lean edit files a task.

- **Wild: `sampo blame "<command>"` for behaviour** — FEATURE — value 3 — effort M — risk low — category: archaeology
  Why: wild. Keep a golden corpus of hook payloads and their verdicts and context bytes per commit, so the commit that last changed the verdict for `git push --force` can be found without reading diffs.
  Done when: `sampo blame "git push --force"` prints the commit and the verdict before and after, found by bisecting the corpus.

- **Wild: keep overruled review concerns as dissent that reopens on incident** — FEATURE — value 3 — effort M — risk low — category: memory
  Why: wild. Cold reads that fail without a quotable line are dropped, so their concerns vanish. A dissent record keyed by file and function would resurface in the brief of any later FIX touching it.
  Done when: a dissent filed on a Ward function appears in the Context of a new task that edits that function.

- **Wild: set self-edit ambition by weather** — FEATURE — value 2 — effort M — risk med — category: autonomy
  Why: wild. From recent revert rate, red trains and lean debt, Kalevala computes a daily self-edit tier. Stormy days allow only data and deletion edits, clear days allow core-area edits through the soak path.
  Done when: the morning card shows the tier and its inputs, and a test with a high revert rate makes Kalevala refuse a core-area edit.

Next question: Does a Ward hook crash or a missing hook-read file fail open today, and is there a fixture that fails if it does?
Next question: Do hooks run from the same tree lanes merge into, or from a released copy, and what does a session see mid-merge?
