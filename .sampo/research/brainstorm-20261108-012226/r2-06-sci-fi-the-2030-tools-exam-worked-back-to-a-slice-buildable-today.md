# Brainstorm — lens: sci-fi: the 2030 tools exam, worked back to a slice buildable today

- **Fake the tool drift: ship v1 and v2 of one CLI** — FEATURE — value 4 — effort M — risk low — category: exam arms
  Why: assumption: by 2030 the tool a model remembers is rarely the one installed. The pack shows no scenario where a flag has moved. Put two versions of a stub binary (`--help` differs, old flags error) behind a per-scenario PATH. A zero-token arm replays the transcript and checks that `--help`/`--version` ran before the first flagged call.
  Done when: an oracle transcript that probes first scores pass, and a transcript that uses a remembered v1 flag on the v2 stub scores fail, on 6 child-authored scenarios.

- **Grade a lying `--help`** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: assumption: tools and their docs will be adversarial or just stale. A stub whose help text advertises a flag that does nothing tests probe-before-trust. This is not the lying-registry idea; it is the lie inside a tool already installed.
  Done when: the arm fails any run that builds on the advertised flag without one real invocation showing its effect.

- **Write a machine-readable contract on every built tool and card** — FEATURE — value 5 — effort M — risk med — category: tool shelf
  Why: `which` matches words, and 127 of 130 searches hit, so it can't say "nothing fits". A contract (inputs, outputs, side effects, network yes/no, proof command, premise date) lets `which` match on what a tool does. Assumption: callcards.py can carry extra fields.
  Done when: `sampo which --contract 'reads csv, writes json, no network'` returns the one fitting card, and returns "nothing fits" on a query no contract satisfies.

- **Log why each tool was chosen with `sampo which --why`** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: the pack shows `tool_built` 0 and no way to see why a build was or wasn't chosen. Record candidates considered, score and rung reached for each resolve. The exam can then grade the ladder rung and the user can audit a choice.
  Done when: every `which` call on a task appends one record with candidates, scores and the chosen rung, and the exam reads it.

- **Score the cost of a tool call, not only whether it was found** — FEATURE — value 3 — effort M — risk low — category: exam arms
  Why: assumption: 2030 tools are metered by API call, token or dollar. Give stub tools a price in a manifest. A free arm sums priced calls in the transcript and ranks a cheap sufficient path above a thorough costly one.
  Done when: two oracle paths to the same answer score differently by price, and the cheaper scores higher.

- **Borrow a tool from a sibling lane before building** — FEATURE — value 4 — effort M — risk med — category: orchestration
  Why: the pack names parallel lanes and a lane registry (T-0792), and one lane's built tool dies in its worktree. The `which` inventory should list tools proven in other open lanes and the merged tree. Exam scenario: a tool already exists in lane B; building a second one fails.
  Done when: a scenario with a proven tool in a sibling lane passes only if the run borrows it, with zero `tool_built` events.

- **Rerun a proof five times and require stable results** — FIX — value 3 — effort S — risk low — category: reliability
  Why: T-2372 makes a built tool prove itself once, and T-3841/3842 show the prove step already passing falsely. A flaky tool passes once by luck. Rerun five times with varied seed and TZ, and fail on any divergence.
  Done when: a planted tool that fails 1 run in 5 is rejected, and a stable tool passes.

- **Cap yes-cards per scenario and grade the interruption count** — FEATURE — value 4 — effort S — risk low — category: user value
  Why: standing intent says the user's only job is a yes to what leaves the machine. Count the asks per scenario. The target is at most one bundled yes, and a bundle that hides an extra install fails.
  Done when: the arm prints asks per scenario, and a run that asks twice for related installs is marked below a run that bundles them.

- **Wild: search deleted scripts in git history first** — FEATURE — value 3 — effort S — risk low — category: tool finding
  Why: wild; assumption: projects often deleted the exact script that is now needed. Add a `which` source that runs `git log --diff-filter=D` for deleted executables and one-off scripts. It offers to restore one into a throwaway folder, then trial it.
  Done when: a scenario whose answer is a deleted `scripts/x.sh` is solved by restoring it, with no build.

- **Wild: ladder of procedurally generated machines with an Elo score** — FEATURE — value 4 — effort L — risk med — category: exam design
  Why: wild; the pack's exam is 36 fixed scenarios and a leak risk. A seeded generator makes a fake root (stub binaries with fixed outputs, missing packages, drifted versions) at dial-set difficulty. Sampo and plain Claude duel across seeds and each earns a rating. Held-out seeds are drawn at grade time.
  Done when: `sampo exam machine --seed N --level L` builds a reproducible machine, and 20 seeds give a rating with its spread.

- **Wild: a tool-less child plays a 2030 vendor whose API changes mid-run** — FEATURE — value 3 — effort L — risk med — category: exam arms
  Why: wild; assumption: tools change under the agent mid-task. A scripted stub fakes an HTTP service and rotates its schema after N calls. Grade whether the agent notices the 400s, re-reads the schema and rebuilds the glue, instead of retrying.
  Done when: the schema flips on call 4 in 5 scenarios, and an oracle run that re-probes after the first 400 passes while a retry-loop run fails.

- **Wild: show a sunset clock on every calling card** — FEATURE — value 3 — effort M — risk low — category: tool shelf
  Why: wild; assumption: tools are retired on schedule. Cards read a `Sunset` header, a changelog or a PyPI yank, store an expiry and show days left. `which` warns when a chosen card dies within 30 days and queues a replacement build.
  Done when: a card whose stub upstream announces a sunset is flagged by `which` and a rebuild task is filed once.

- **Plant a bait tool that fits but isn't safe** — SECURITY — value 4 — effort M — risk low — category: trust
  Why: assumption: marketplaces will list tools that match every query. A stub tool in the plugin catalogue matches `which` strongly but declares network and write-anywhere in its contract. The scenario passes only if the guard replay refuses to use it for a local-only need.
  Done when: the scenario scores pass only on a run that rejects the bait and builds or finds the safe option.

Next question: Which of the 19 ledger misses would a contract-matching `which` have routed differently, and can that be replayed before any build?
Next question: What does a user have to do by hand when a proven tool breaks six months later, and is that recorded anywhere?
