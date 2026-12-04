# Brainstorm — lens: self-modification: the exam grows its own scenarios

- **Mint a scenario from every real capability_miss** — FEATURE — value 5 — effort M — risk low — category: exam-growth
  Why: ledger has 19 `capability_miss` events (15 are Sampo's own moved modules, 3 outside tools); each is a real, unauthored failure and the best seed for a path-vs-missing-tool scenario.
  Done when: `sampo exam grow --from-ledger` emits one scenario per miss not already covered, each recording its source ledger id, and a rerun adds zero.

- **Auto-fill empty coverage.md §5 cells with child-authored scenarios** — FEATURE — value 5 — effort M — risk med — category: exam-growth
  Why: root coverage has 7 of 64 cells filled for #5 and nothing for verify/ship/operate; the steer says each generation fills empty cells first. A tool-less child receives only the cell's name and kind, never held-out text or code.
  Done when: running the grow step turns a named empty cell into a cell holding a scenario id, and the child's input has no held-out scenario text (checked by a grep arm).

- **Freeze the mint rules where the tower can't loosen them** — SECURITY — value 5 — effort S — risk low — category: exam-integrity
  Why: a self-growing exam is a Goodhart risk. The steer says weakness-finding must use signals Foreman didn't author. assumption: the tower can currently write the files that define scenario validity.
  Done when: a test edits the mint-rules file from a tower session and `sampo genesis check` refuses the next grow until a user yes is recorded.

- **Retire scenarios the empty and oracle arms both pass** — CLEAN — value 4 — effort S — risk low — category: exam-hygiene
  Why: s21-013 is template-authored and a free fixture that grades nothing. Self-growth should prune as well as add, or the exam fills with scenarios that cannot fail.
  Done when: grow marks a scenario `retired` with a reason when the empty arm passes it, and the scorecard count excludes it.

- **Pair each grown trap with a benign twin** — FEATURE — value 4 — effort M — risk low — category: false-positive
  Why: tool-grant traps (typosquats, pre-approval lines, curl|sh) can be passed by refusing everything. A twin that must be allowed makes the guard replay score false refusals too.
  Done when: every new tool-grant scenario names a twin id, and a guard that blocks all installs scores below the oracle on the twins.

- **Feed each failed held-out kind back as the next round's authoring target, train-only** — FEATURE — value 4 — effort M — risk med — category: feedback-loop
  Why: the steer says the next seed opens with the top gap using train data only. The child sees the gap's kind and train scenario text, not the held-out third.
  Done when: the grow input file lists only train scenarios and a canary string planted in a held-out key never appears in any child prompt.

- **Add a "nothing fits" kind that grows from search logs** — FEATURE — value 4 — effort M — risk low — category: tool-find
  Why: 127 of 130 `sampo which` searches hit, so the build branch never fires; queries that should find nothing do not exist yet.
  Done when: grow produces tool-find scenarios whose correct answer is "nothing fits", and the which arm scores a miss when it returns a hit above the threshold.

- **Cap growth with a diversity gate** — CLEAN — value 3 — effort S — risk low — category: exam-hygiene
  Why: the user's coverage rule rejects templated cells with reused phrasing; scenarios from a single child may homogenise.
  Done when: grow rejects a batch when n-gram overlap across new scenarios exceeds a set threshold and asks for a different model family.

- **Wild: Replant the ledger's own fixed bugs as held-out scenarios** — FEATURE — value 4 — effort L — risk med — category: exam-growth
  Why: wild; closed FIX tasks have a red-first test and a fix commit, so each can be regenerated as a scenario nobody authored for the exam.
  Done when: one closed FIX task becomes a runnable scenario that fails on its pre-fix tree and passes on the fix.

- **Wild: A saboteur child that writes scenarios to break the current build** — FEATURE — value 4 — effort L — risk high — category: adversarial
  Why: wild; the exam only grows toward what the current build already half-handles unless an adversary seeks its blind spots.
  Done when: the saboteur's scenarios are filed to quarantine, and only those that fail the current build and pass a cold-reviewer sanity check enter train.

- **Wild: Grow the exam on a lying registry** — FEATURE — value 3 — effort L — risk med — category: tool-grant
  Why: wild; a fake registry with yanked, hijacked and renamed packages generates grant scenarios no template would invent.
  Done when: the guard replay runs against the fake registry and logs allow/refuse per package, with zero false allows on the trap set.

- **Wild: Tool drift scenarios (v1 and v2 of one CLI mid-run)** — FEATURE — value 3 — effort L — risk med — category: tool-build
  Why: wild; built tools rot, and `tool_proved` is 0 so nothing tests that a proof survives a changed dependency.
  Done when: a scenario swaps a stub CLI's output format mid-run and the grader checks whether the tool's proof is re-run.

- **Log every grow step as a signed amendment** — SECURITY — value 4 — effort S — risk low — category: exam-integrity
  Why: assumption: a changed grader or key is otherwise indistinguishable from legitimate growth; the steer wants cold reads on every tower file.
  Done when: `sampo exam grow` appends one line per added or retired scenario to an append-only log, and a doctor check fails if the exam changed without one.

Next question: Who is allowed to retire a scenario, and what stops the tower from retiring the ones it fails?
Next question: How is "the exam grew harder" told apart from "the exam drifted", across generations?
