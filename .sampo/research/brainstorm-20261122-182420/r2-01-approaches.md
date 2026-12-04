# Brainstorm — lens: approaches

- **Gate main from a remote CI candidate branch** — FEATURE — value 5 — effort M — risk med — category: ship
  Replaces: the local push hold, the single machine suite slot, and the 7200 s cap. Ship pushes the certified sha to `ship/candidate`. CI runs the suite sharded across runners and a bot fast-forwards main on green.
  Why: no push for 2 days, with ship stuck behind a niced verify suite. The task "macOS red: probe diagnostics" suggests CI already exists. assumption: GitHub Actions is configured and has minutes to spare. It works under any harness and puts zero suite CPU on the 16 cores.
  Done when: a candidate sha reaches main within 20 min of green, and the ship log shows no local suite run or slot wait.

- **Close the direct-commit door** — CLEAN — value 4 — effort M — risk low — category: ship
  Replaces: the push-hold self-gate that re-judges every direct trunk commit touching hook/lib code (66 min on the same 20 commits). The trunk ref accepts only lane-train merges, and hand work becomes a one-file "hand lane" that gets judged once.
  Why: the re-judging exists only because commits arrive outside the lane path. assumption: most of the 20 direct commits were lead hotfixes or hand closes.
  Done when: a non-train commit to trunk is rejected, and 7 days of ship logs show zero self-gate judgments.

- **Select tests from a per-test coverage map** — PERFORMANCE — value 5 — effort M — risk med — category: test cost
  Replaces: the full suite at land gate, verify and ship (69.5 CPU-s per lane, load 15.5/16). A nightly run records which tests cover which lines (711 test files). Each lane then runs only the tests covering its changed lines plus a fixed smoke set, and the full suite runs nightly and per release.
  Why: duplicate suite runs are the biggest CPU line in the pack.
  Done when: median test CPU per lane is ≤15 CPU-s, and nightly full runs find ≤1 escape per 100 lanes.

- **Dark-launch hook and guard changes in shadow mode** — SECURITY — value 4 — effort M — risk med — category: guard safety
  Replaces: the minutes-long hook bench as a train gate and push gate. Changed hook code runs beside the old code on real tool calls and logs divergences. It is promoted after N calls with no divergence where the new code allows what the old denied.
  Why: hooks run on every tool call, and the bench gate costs minutes per batch and per ship. Live traffic is a better oracle than a synthetic bench, and the Ward is never weakened because any new allow blocks promotion.
  Done when: a guard change promotes automatically after 500 live calls with a divergence report, and no train or ship runs the bench.

- **Bounce conflicts to the author session and drop the cold resolver** — FIX — value 3 — effort S — risk low — category: land
  Replaces: the resolver agent (18 give-ups today, then a person). On a rebase conflict, the lane's own builder session resumes with the conflict as its fix round and `verify` as the oracle.
  Why: the builder holds the context and the resolver reads cold. assumption: builder sessions can be resumed within the cache window.
  Done when: resolver give-ups drop from 18/day to ≤3, with no person involved in a conflict.

- **Carve sealed packages with contract tests** — CLEAN — value 4 — effort L — risk med — category: architecture
  Replaces: one 229-module blob where every lane shares one suite, bench and conflict domain. About 8 packages get declared public APIs. A lane's scope is a package, so tests, leases and conflicts are per package.
  Why: briefs over 16k chars land first time only 48% of the time. Hot-file conflicts and whole-suite gating both come from the lack of boundaries.
  Done when: 80% of lanes touch exactly one package, and a lane's gate runs that package's tests plus the contract tests of its dependents.

- **Serve briefs lazily as a 1k kernel plus pull by section** — PERFORMANCE — value 3 — effort M — risk med — category: builder context
  Replaces: the 8–16k char brief pushed whole into every builder. The builder starts from the criteria and scope and calls `sampo brief get <section>` on demand.
  Why: first-time landing falls from 93% to 48% as briefs grow. assumption: the extra pull calls cost less than the carried bulk.
  Done when: median brief delivered is ≤2k chars, and first-time landing for former >16k briefs is ≥80%.

- **Make the declared lane scope an OS write allowlist** — SECURITY — value 3 — effort S — risk low — category: isolation
  Replaces: out-of-scope edits caught later by the intent lens or by a conflict. The lane's Landlock writable set equals its `scope=`, and a write outside it parks the lane with a one-line reason.
  Why: `landlock.writable_for` and `sampo check --lock` already exist, so this is a policy change rather than new machinery.
  Done when: a builder write outside scope fails at the syscall and the lane is parked with that reason.

- **Wild: race Approach A against B instead of the rival read** — FEATURE — value 3 — effort M — risk med — category: planning
  Replaces: the cold rival model read when Choice is under 80%. The plan already lists 3+ approaches, each with a "fails if". The top two are built on cheap models in parallel and the first all-green `verify` wins.
  Why: the "Choice N%" gate pays for opinions where a measurement is available. assumption: a duplicate cheap build costs less than a rival read plus the rework it triggers.
  Done when: on 20 sub-80% plans, race wins match or beat rival-read outcomes on fix rounds at ≤ the token cost.

- **Wild: shed unmet criteria into child lanes when the token stake runs out** — FEATURE — value 3 — effort M — risk med — category: lane budget
  Replaces: the fix-round spiral on oversized lanes. Each lane gets a token and time stake. On exhaustion the builder commits what is green, and the unmet criteria are auto-filed as child lanes with a checkpoint receipt.
  Why: brief size predicts failure, and decomposition by observed failure beats decomposition by guess.
  Done when: no lane exceeds 2× its stake, and the shed criteria land through the children.

- **Wild: regenerate-a-module probe** — FEATURE — value 3 — effort M — risk low — category: test quality
  Replaces: guessing where tests are thin. Nightly, a cheap model rewrites one module from its tests and docs only. A pass means the spec is sound, and a fail means the tests under-specify the module.
  Why: assumption: under-specified modules are where reviewers and fix rounds concentrate.
  Done when: a report ranks modules by regeneration pass rate, and the correlation with fix-round rate is measured.

Next question: What share of the 20 direct trunk commits were hand closes forced by strict close gates, and what share were lead hotfixes?
Next question: Is a remote CI runner already configured for this repo, and what minutes budget would a sharded push suite get?
