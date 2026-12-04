# Brainstorm — lens: inversion

Inversion lens: instead of asking how a tower finishes, I ask what would make it stop falsely, never stop, or finish something nobody can tell is finished. Each idea turns a failure into a check. The pack is very dense, so I leaned on the evidence in it and kept the mechanisms narrow.

- **Write the obituary, then orphan-count it** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: assumption: pre-mortems exist, but nothing measures whether each imagined cause already has a check. A tool-less child reads only gen-0 and the repo and writes "this tower died because…" in the past tense. Each cause is matched to an existing check or hold, and unmatched causes become filed probes.
  Done when: `sampo genesis obituary` prints "N causes, M with a check, N-M orphans", and every orphan has a filed task id.

- **Keep an anti-DONE list with witnesses** — FEATURE — value 5 — effort M — risk low — category: done-detection
  Why: the pack's "knows when it's actually done rather than merely stopped" and the T-3841 vacuous-prove FIX. Each tower carries a list of states that must never read as done (zero filings, zero examined, a prove that passes on the start tree, a plan with no open leaf). Each entry has a detector and a planted fixture.
  Done when: DONE is refused unless every anti-state detector has fired on its fixture in the last sweep.

- **Require a witness for every shipped capability** — FEATURE — value 4 — effort L — risk med — category: verification
  Why: the standing rule that every capability needs a real session path, plus the "is anything watching this" gap. On a scratch copy, delete or disable each capability in turn and check whether any exam scenario, outcome or test goes red. Capabilities nothing notices are marked unwitnessed and don't count toward coverage.
  Done when: the coverage report lists an "unwitnessed" count per tower, and a planted dead capability shows up in it.

- **Invert each steer and check the plan notices** — FEATURE — value 3 — effort M — risk low — category: steers
  Why: the user's steers keep changing premises (SESSION_K's 5-hour window went away on 2026-11-08). For each standing steer, a child writes its negation and the plan is diffed against it. Steps that would be identical under both a steer and its negation show the steer is decorative.
  Done when: a report names the steers with no plan step that depends on them, with one example.

- **Give every constant a reverse rationale** — FIX — value 3 — effort S — risk low — category: premises
  Why: SESSION_K moved from 2 to 4 because a host fact changed, and no one was told. Each cap carries "this is wrong if X", a one-line falsifier with a cheap probe, run on the hourly tick.
  Done when: a unit test fails for any cap or constant in the tower code that has no falsifier line, and a planted false premise raises a task.

- **Put a never-stops guard on the stop rule** — FEATURE — value 4 — effort S — risk low — category: liveness
  Why: the user's "stopped vs done" concern has an opposite failure, a climb that keeps filing forever. Each round must name what is still missing in terms of a gen-0 clause, or the next round doesn't start. Rounds whose filings all trace to no clause are flagged as drift.
  Done when: a fixture round whose filings cite no clause ends the tower with stop class "drift".

- **Make each plan step state its cheapest disproof** — FEATURE — value 3 — effort M — risk low — category: planning
  Why: assumption: steps are accepted on a rationale, not a refutation attempt. The step spec adds one line, "I'm wrong if this command shows Y". The sweep runs these lines before marking the step done.
  Done when: a step with a failing disproof line cannot be closed, and one with none is rejected by lint.

- **Count what the user's absence hides** — FEATURE — value 4 — effort M — risk low — category: unattended
  Why: the user's asks repeatedly came from things they discovered by hand: 22 unmerged lanes refusing builders, the live server serving old code, skills renamed mid-session. The tick adds "silent for N hours" probes: what should have changed and didn't (no merge, no ship, no filing, no session start). Each one becomes a named stall.
  Done when: a fixture with no ship for 6 hours yields a stall record naming "ship lag", with no model call.

- **Wild: run an un-finisher twin** — FEATURE — value 4 — effort L — risk med — category: red-team
  Why: wild. After DONE, a sandbox child applies realistic world changes (a dependency bump, a host release, a renamed plugin) and files what breaks. Each break lowers the tower's "done holds" score.
  Done when: one finished tower gets a week of twin runs, and at least one filed break is accepted as real.

- **Wild: turn the tower on its own retirement** — FEATURE — value 3 — effort M — risk low — category: simplification
  Why: wild; this follows the user's habit of dropping premises that turn out wrong. Every N rounds a child is paid only for steps or files it proves a tower no longer needs, with a one-line proof that deleting them changes nothing measured.
  Done when: one round deletes at least one session step or template with a passing before/after run.

- **Wild: write the complaint before the user does** — FEATURE — value 4 — effort M — risk low — category: unspoken needs
  Why: wild; the 8 blind-spot asks share a shape (Sampo's own day-2 operation). A child reads the last week's commits and writes the angry message the user would send, in their own register. Each claim in the message becomes a probe to check.
  Done when: at least one such message, scored against the user's actual next-day asks, matches a real ask.

- **Stamp "done for whom" on every close** — FEATURE — value 3 — effort S — risk low — category: done-detection
  Why: assumption: closes mix "the test passes" with "the user sees it". Each close names the observer (test, cold read, running service, user) and which of them has seen it.
  Done when: the close receipt prints one of those four observers, and a task closed with none is refused.

Next question: which of a finished tower's guarantees silently expire on a host or plugin version change, and does anything re-check them?
Next question: what share of the tower's stops were stops the user later corrected by hand, per stop class?
