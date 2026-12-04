# Brainstorm — lens: simplicity

- **Collapse the four take-back paths into one resume rule** — CLEAN — value 5 — effort M — risk med — category: runner recovery
  Why: Lanes stick in four ways (dirty worktrees, the "changes needed after N fix rounds" string miss, blocked lanes, and the recovery cap of 2), and each needs its own patch. One rule ("resume if the tip moved or the cause cleared, else park with a reason") would cover all four.
  Done when: a replayed fixture of each of the four stuck states resumes or parks with one shared code path, and `resume_cause` has a single branch.

- **Name models by tier, not vendor id** — CLEAN — value 4 — effort S — risk low — category: model routing
  Why: T-1477 shows the default openai alias is deprecated, so pinned model ids keep going stale. Callers should ask for `cheap`, `mid` or `strong` and let one table per provider map the tier to a model.
  Done when: no call site outside the tier table names a vendor model id, and a test fails if a tier maps to a deprecated id.

- **Replace the usage pace model with one weekly ceiling** — CLEAN — value 4 — effort M — risk med — category: budget
  Why: The pace model (`fmbudget.degrade`, `--pace off`) is complex, and the pack says weekly usage is on pace to run out about 28 h early. A single weekly token ceiling with a stop line delivers the same protection with less logic. The standing rule against modelling a 5-hour window stays in force.
  Done when: one setting caps weekly tokens, and a test shows work stopping at the line and resuming after the reset with no pace state read.

- **Send brainstorm packs a category count, not the whole idea list** — PERFORMANCE — value 4 — effort S — risk low — category: brainstorm cost
  Why: The "Ideas so far" block runs to several hundred lines, and every child gets all of it. Most of that is near-duplicate wording. A per-category count plus the top 30 titles would cut pack size and still stop repeats.
  Done when: a pack built from this repo's current idea set is under 15% of its present size, and a dedupe check still catches a planted duplicate title.

- **Cut lesson confidence to keep-or-drop** — CLEAN — value 3 — effort S — risk low — category: lessons
  Why: T-0217 is deferred as a rising-confidence model. Recall stats and a rising score are extra machinery for a lesson that either helped or didn't. Keep it, or drop it after N unhelpful recalls.
  Done when: lessons carry one boolean plus a recall count, and the deferred T-0217 is closed with that reason.

- **Group blocked tasks under the one thing that unblocks them** — CLEAN — value 3 — effort S — risk low — category: backlog
  Why: T-0335, T-0336, T-0337 and T-1366 all wait on live access to the codex, gemini and opencode CLIs. Eight blocked tasks are really one unblock. A single "needs live agent CLIs" line makes the real wait visible.
  Done when: `fm` lists each blocked task under a named unblocker, and the list is one line per unblocker.

- **Fold the "Later from T-0760" buckets into one backlog file** — CLEAN — value 3 — effort S — risk low — category: backlog
  Why: Twelve deferred tasks (T-0788 to T-0799) are bucket headers that hold other ideas, which is a second backlog inside the task list. One file, one line per idea, with a status column, does the same job.
  Done when: the twelve buckets are gone from the task store and every idea they held appears once in the backlog file with its status.

- **Keep a one-lane serial mode as the default fallback** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: Wild: the pack shows repeated pool crashes (T-7284, T-7195, T-7409) and each one stops the whole factory. A serial mode that runs one lane at a time costs speed but cannot fail that way, so it becomes the fallback whenever the pool is unhealthy.
  Done when: forcing a pool crash drops the runner to serial mode, lanes keep landing, and the Board says "serial" until the pool passes a health check.

- **Wild: a one-line status in the shell prompt replaces opening the Board** — FEATURE — value 3 — effort S — risk low — category: surfaces
  Why: Wild: the user keeps asking "why is landing slow" and checks progress by hand. A prompt segment such as `sampo: 3 landing · 1 waits on you` answers that at a glance, with no browser or pane needed.
  Done when: the segment renders in bash and zsh within 50 ms, shows the "waiting on you" count only when it is non-zero, and hides itself when no project is open.

- **Wild: turn orchestration into one prompt plus the test suite as the only spec** — FEATURE — value 2 — effort L — risk high — category: architecture
  Why: Wild: most of the runner's code exists to handle cases the tests already name. A capable local model reading the spec and the suite might produce the lifecycle itself, which would shrink the codebase to a prompt and tests. This is a research bet, not a plan, and it needs a benchmark gate before anything replaces working code.
  Done when: on a copy of the repo, a generated lifecycle passes the full suite and the existing roundtrip gate, with lane throughput measured against the current runner.

- **Wild: let one verb reproduce any stuck lane from its ask** — FEATURE — value 3 — effort M — risk med — category: debugging
  Why: Wild: when a lane is stuck, the lead rebuilds the picture from logs. A single `sampo replay <lane>` that replays the brief, the tip and the verdicts would give the same picture in one command.
  Done when: replaying a parked fixture lane reproduces its recorded verdict and reason without calling a model.

Next question: Which of the current gates (doctor, roundtrip, bench_hooks, the four left out) would still catch a regression if the runner dropped to serial mode, and which ones only ever run on the pool path?
Next question: How many of the seven recent FIX asks came from the same three code paths, and would collapsing those paths remove them before new ones appear?
