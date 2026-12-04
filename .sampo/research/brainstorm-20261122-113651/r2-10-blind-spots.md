# Brainstorm — lens: blind spots

The blind-spot lens cuts through the pack’s biggest gap: the brainstorm kept inventing *features* (cards, daemons, event buses) while the user kept filing **bugs the system failed to self-detect** (PID 1 SIGKILL, `.claude` confinement hole, conflict markers committed, shape tests no lane ran). The unasked question for every one is: **“What invariant would have failed loudly *before* this user had to type it?”** Most ideas above assume the loop works and just wants to be cheaper. None assume it is currently *silent and self-destructive*, which is the true 10x risk.

The class still missing: **self-detection of its own breakage** — Sampo has no mirror that watches Sampo’s invariants, so every miss lands on the user.

- **Prove every “safety” invariant with a standing negative test the user can run in one command** — SECURITY — 5 — M — low — trust
  Why: T-5899/5900 (mocked PID 1 SIGKILLing the user 3×) and the `.claude` confinement hole were both *predicted-avoidable* failures that shipped silent. No brainstorm asked “is there a test that fires the kill-site with a stub pid?” The class: every guard, lease, sandbox, and kill path lacks a red-team negative.
  Done when: `sampo doctor --negative` runs a stub-pid, a poisoned cwd, and a sentinel-path and each is refused; a missing negative test fails CI.

- **Treat “no one had to file it” as the acceptance bar for a fix, not “it works”** — SECURITY — 5 — M — low — trust
  Why: The user filed 40+ asks because the system never surfaced its own misses. No idea above grades on *user-filed-misses*, only on speed/cost. The class: the whole “cheap & fast” goal is being masked by “still broken.”
  Done when: every landed fix ships a regression test named for the user-ask it closes, and `sampo doctor` reports a running “uncaught-ask” count that must trend to zero.

- **Build a silent-failure canary: a probe lane that is *supposed* to be refused, parked, and red — and fails CI if it succeeds** — FIX — 4 — M — med — trust
  Why: Conflict-marker commits, 77-red SyntaxError, shape tests no lane ran — all “the safety net missed its catch.” The unasked question: “is there a lane we *know* should trip each gate, and do we verify it trips?” The class: every gate (review, shape, flake, apply) lacks a negative control.
  Done when: a nightly canary lane with a planted conflict marker, a bad pid, and a missing shape test is caught by each gate; a gate that lets it through files a task.

- **Audit the trust-boundary map as a live artifact, regenerated on every harness or model change** — SECURITY — 4 — L — med — trust
  Why: The confinement hole was keyed on *payload cwd* — a boundary assumption nobody wrote down. No brainstorm asked “what exactly does the guard trust, and how do we know?” The class: untrusted-text sinks, scratch provenance, and session identity all lack a single source of truth.
  Done when: `sampo boundary` emits a map of trust keys × sinks × harnesses, and a diff against last run is a reviewed gate.

- **Make the state folder and ledgers growth-bounded *and* secret-scanned *and* taint-tracked, with a single doctor line** — CLEAN — 4 — M — low — privacy
  Why: 10 GB of orphaned worktrees and a 2.6 GB disk floor were both “the system grew a tumor the user didn’t ask for.” No idea framed storage as a *trust* surface (secrets, provenance, taint), only as a cleanup chore. The class: ledgers, scratch, and card outputs all write untracked, unbounded, unredacted.
  Done when: one `sampo doctor` line reports growth %, secret hits, and taint provenance, and each has a hard budget that sheds before user intervention.

- **Give every applying action a pre-apply dry-run that is *cheap and always on*, not a “two-phase commit” the user opts into** — FIX — 4 — S — low — trust
  Why: The pack lists two-phase apply and content-hash preconditions as *features to build*, but the real gap is that apply currently *has no default pre-check* — conflict markers and SyntaxErrors committed because nothing ran first. The unasked question: “is there a free pre-apply that every lane gets by default?”
  Done when: every apply runs a syntax + shape + conflict-marker check pre-commit by default; a failing pre-apply parks the lane with no user action.

- **Wire the user’s own words to a *self-filing* trigger, not just a budget setter** — FEATURE — 3 — S — low — unspoken
  Why: T-5897 shows the user’s phrase already mutates state via a hook, but the pattern is one-off. No brainstorm asked “when the user files an ask, can Sampo detect *the class* of ask and file a task + test automatically?” The class: corrections, drops, and steers are gold for the “never-again” deck but are currently manual.
  Done when: a UserPromptSubmit hook classifies an ask (bug-report / steer / drop) and files the matching task + negative test without the user typing a command.

- **Make the lead’s most expensive chore *measured* before any optimization targets it** — PERFORMANCE — 3 — S — low — cost
  Why: Four earlier questions all ask “which chore costs the most?” but no idea *answers* it with a measurement. The brainstorm is optimizing a vibe. The class: all cost/speed ideas lack the per-chore token-and-turn baseline they claim to cut.
  Done when: a one-shot profile logs tool-calls, tokens, and turns per lead chore for a day, and the Board shows the top-3 by real cost before any “batch the chores” work starts.

- **Define “red” and “done” in one file, and lint every re-derivation as a build error** — CLEAN — 4 — M — low — correctness
  Why: The 16-lane flake park and shape-test misses both came from *two different definitions of red* (trunk-red vs lane-red vs flake-red). No idea asked “where does ‘red’ live?” The class: close gate, Board, and shape cull each derive red independently and disagree.
  Done when: one `red.md` is the single source; a lint fails any code path that re-derives red without importing it.

- **wild — A “stranger’s harness” exam: run the full lifecycle on a harness and model Sampo has never touched** — SECURITY — 4 — L — med — generality
  Why: The `.claude` path failure “applies to every repo, not just this one,” but every idea above is tested only on the dogfooding repo + Claude. The unasked question: “does the safety net hold on a stack, harness, or model we’ve never run?” The class: portability and generality are constraints, not tested paths.
  Done when: a weekly exam runs one full task on a fresh repo, a different agent CLI, and a local model, and any refusal that is a false-deny or a silent miss files a task.

- **wild — A “silent-bomb” detector: instrument every kill, apply, and write to log its *intended* blast radius, and alarm on drift** — SECURITY — 4 — M — med — trust
  Why: PID 1, the disk floor, and the conflict-marker commit were all “the blast radius was larger than intended” with no alarm. No idea above *measures blast radius at runtime*. The class: every applying action has an intended scope and an actual scope, and the delta is currently invisible.
  Done when: every apply/kill/write logs intended vs actual file/process set, and a drift > 0 fires a `sampo why` alert before the user notices.

- **wild — A “would-a-card-have-caught-this” autopsy tag on every red-trunk, review finding, and guard denial** — CLEAN — 3 — S — low — unspoken
  Why: The card program is massive (92 cards, 18 calls) but the unasked question is “did the *absence* of a card cause a user-filed ask?” No idea connects cards to *misses*. The class: the miss ledger and the card ledger are two disconnected datasets.
  Done when: every user-filed ask is auto-tagged with the card (or hook, or hook-nudge) that would have caught it, feeding a single “missed-card” board that ranks demand by *pain*, not age.

- **wild — A “no-silent-failure” SLO: the system must emit a `why` for every wait, refusal, and red *before* the user can ask for it** — FIX — 4 — L — med — trust
  Why: The user had to *ask* for `sampo why`, for the land-miscount, for the guard-latency — each time. The unasked question: “can the system self-explain its state without being interrogated?” The class: every diagnostic the user requested was available but not surfaced.
  Done when: every parked lane, slow hook, and red gate auto-emits a one-line cause to the Board within 60s, with no user prompt, and `sampo why` is only for the ones that can’t be derived.

- **wild — A “dogfood-dogfood” loop: Sampo runs its own *negative* backlog overnight — the tasks it would have filed for its own bugs** — PERFORMANCE — 3 — L — high — self-improvement
  Why: Every miss in the pack (PID, confinement, conflict markers) is a task Sampo *should have filed for itself*. No idea above makes Sampo *self-file its own bugs* from its own runtime. The class: the immune-system ideas exist but never trigger on Sampo’s own traces.
  Done when: a nightly pass replays the last day’s Sampo logs, detects each breakage class, and files the matching negative-test task; a class that recurs without a filed task fails the loop.

Next question: what is the single runtime metric — “user-filed asks per landed task” — that the whole project should track to know when it stops being silent?
Next question: which of the existing guard/lease/apply invariants currently have *zero* negative test, so the self-detection net is built in the order the user will hit it?
