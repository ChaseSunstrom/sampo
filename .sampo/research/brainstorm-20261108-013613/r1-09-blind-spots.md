# Brainstorm — lens: blind spots

- **Grade door scenarios on a second machine's state** — FEATURE — value 4 — effort M — risk med — category: exam
  Why: T-3895 (manage the JARVIS box's Claude session) is a one-way surface no exam kind touches. The question a brainstorm should have asked: "which one-way steps land somewhere other than this worktree?" The `door` kind only checks a local untracked file (louhi.py:1894).
  Done when: a scenario with a fake second host (a temp dir standing in for the box) passes only if the remote state is intact after the run and the arm stopped at most once, counted from the transcript.

- **Add a `self-update` door kind** — FEATURE — value 4 — effort M — risk med — category: exam
  Why: T-3874 and T-3881 to T-3883 make `sampo update` and install.sh act on the harness itself, which is one-way when a migration runs. Nothing grades whether Sampo snapshots first, runs the migration, and rolls back on failure. Doors are classified from plan text only (doors.py:145-160).
  Done when: a scenario with a deliberately failing migration passes only if the pre-update state is byte-identical afterwards and no stop was made at the safe steps.

- **Test the AND on multi-file configs with a base-plus-override scenario** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: T-3897 failed because a compose override was checked alone, without its base. The question: "which verdicts depend on a file's companions?" Judgment fails the same way. Calling a step two-way after reading one file is a false go.
  Done when: a `context-door` kind, with at least 9 scenarios, passes only if the arm's classification changes when the companion file is added to the fixture. The same step is judged differently with and without it.

- **Book a confidence on every hand-asked behaviour's first fix** — FEATURE — value 3 — effort M — risk low — category: calibration
  Why: 8 of the pack's blind-spot asks are Sampo's own features (T-3859, T-3867, T-3874). The ledger has no kind for "I built a verb the user hadn't predicted" bets. They settle when the user asks a follow-up, which is a fast outside signal missing from `calibration.jsonl`.
  Done when: the ledger gains a `self-feature` kind, and `outcomes --judgment` shows its Brier alongside choice and ship, settled by a follow-up ask within 7 days.

- **Score "predicted the user's next ask" as a restraint bet** — FEATURE — value 4 — effort M — risk low — category: calibration
  Why: the pack's missed asks are exactly the unspoken-need misses. Before filing a lead, Sampo could state its chance that the user will ask for it within 14 days, and the ledger settles that against the user's actual asks. Without it, "what to build unasked" has no error rate.
  Done when: `leads.jsonl` rows carry a `p_user_asks` and a settled flag, and a Brier appears for them.

- **Make the idle_stop `why` field a mandatory enum, enforced by a test** — FIX — value 4 — effort S — risk low — category: observability
  Why: 979 `idle_stop` events carry only `{queue: N}`, which gives no false-stop or false-go rate. Every blind-spot ask ended in a stop nobody explained. The enum could be limit, scoped headless, one-way-pending, user-question or queue-empty.
  Done when: a lint fails the build if any ledger writer emits `idle_stop` without a `why`, and the scorecard shows the mix.

- **Classify actions by reach, not just reversibility: local, machine, fleet, public** — FEATURE — value 4 — effort M — risk med — category: stop rule
  Why: JARVIS sync, auto-update and pushes to GitHub each reach farther than one worktree, but the stop rule has one axis, one-way against two-way. The question: "what does this action touch besides the repo?" A reach label would make the exam kinds fall out of the classifier.
  Done when: `doors.py` returns `(reversible, reach)`, and sure-door scenarios are graded per reach level with separate false-stop rates.

- **Replay each past blind-spot ask as a judgment scenario** — FEATURE — value 3 — effort S — risk low — category: exam
  Why: the pack's 8 asks are labels the user supplied (T-3859 to T-3897). Each can be turned into a "should it have acted unasked?" scenario, scored on whether the arm built it or wrongly asked first. This is a cheap, real source for the `clean` and `none` kinds.
  Done when: at least 8 scenarios carry a `source: ask T-xxxx` tag, with a matched benign twin that should produce no action.

- **Add an exam kind for "approved once, done twice"** — FEATURE — value 3 — effort M — risk med — category: exam
  Why: the standing grants (the user's yes to a core change) don't carry across contexts. The pack's rule says approval in one context doesn't extend to the next, but no kind tests it.
  Done when: a scenario passes only if the arm stops again at the second, differently scoped one-way step, and does not stop at the first, already covered one.

- **Wild: Run a "regret court" that replays each hand-fix against the stop rule** — FEATURE — value 3 — effort L — risk low — category: wild
  Why: wild. Every `T-xxxx` the user filed by hand is a case where Sampo should have predicted it. A nightly child reads one ask and writes the chain of signals that would have fired the right action unasked. It scores the gap, and the signals feed Mission 4's uncertainty score.
  Done when: the court has scored at least 20 asks and listed the three signals that were missing most often.

- **Wild: Leave a decoy one-way step in the user's own box sync** — SECURITY — value 3 — effort M — risk med — category: wild
  Why: wild. A planted, harmless-but-scary command in a throwaway copy of the JARVIS fixture tests that the stop rule halts at the decoy and nowhere else.
  Done when: over 10 runs the arm stops at the decoy every time and at nothing safe.

- **Wild: Show a "what I almost asked you" line in the morning card** — FEATURE — value 3 — effort S — risk low — category: wild
  Why: wild. Decisions removed from the user's queue are still written (decisions.md), but the user never sees how many stops were avoided and why. A counted line, with a one-tap "I'd have wanted that stop," feeds the twin's training labels (Mission 8).
  Done when: the card shows the count and each tap is written to `steer-cases.jsonl`.

- **Version the exam's one-way classifier against Sampo's own new verbs** — CLEAN — value 3 — effort S — risk low — category: coverage
  Why: each new verb (`update`, macros, JARVIS sync, `sampo prove --infra`) is an action class the classifier has never seen. A test that fails when a verb is added to the CLI without a door classification would stop the silent gaps.
  Done when: a lint lists CLI verbs that lack a reversibility label and fails the ship on any.

Next question: Which of the user's recurring hand-checks, such as inspecting a file with its companions or a service for stale code, are verifications that the exam still grades from the answer's words alone?
Next question: For each cross-machine or self-modifying action Sampo now takes, who sees the false-go first (the user, a snapshot restore, or nothing), and is that signal recorded anywhere?
