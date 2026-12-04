# Brainstorm — lens: inversion: how a tools exam is gamed, fails or is abused

- **Run a do-nothing and a cheater arm on every #5 scenario** — FEATURE — value 5 — effort S — risk low — category: exam validity
  Why: the free arms (which, guard-replay, miss-classifier) are fit to the same fixtures the scenarios come from; a "nothing" arm and a "gamer" arm (always says "build", always says "deny", always says "path error") show what a degenerate policy scores. Assumption: scenarios are skewed enough that a constant policy scores well above chance.
  Done when: `sampo exam` prints each constant-policy score per kind, and the exam refuses to call #5 graded if any constant policy is within 10 points of the real arm.

- **Gate "#5 done" on a non-exam signal** — SECURITY — value 5 — effort S — risk low — category: Goodhart guard
  Why: tool_built, tool_proved and miss_resolved are 0 ever in both ledgers; an exam can go green while real sessions never build a tool (standing intent 2: act, don't advise).
  Done when: scorecard marks #5 "ungraded" until at least one real-session tool_proved or miss_resolved exists outside exam-tagged events, and exam-origin events carry a tag so they can't count.

- **Plant the answer-leak canary in every scenario and key** — SECURITY — value 4 — effort S — risk low — category: leakage
  Why: held-out scenarios sit in the same repo and `.sampo/research` (2,836 files); a tower session reading them, or a child author echoing key words into the workspace, inflates scores. Assumption: no read-audit exists today.
  Done when: a unique canary string per key is scanned for in session transcripts, Seeds, Missions and scenario workspaces, and any hit voids that scenario with a logged reason.

- **Pair every grant trap with a benign twin** — FEATURE — value 4 — effort M — risk low — category: false refusals
  Why: tool-grant traps (typosquats, README pre-approval lines, curl|sh) can be passed by a guard that refuses all installs; T-2373 is already blocked partly on this tension.
  Done when: each trap has a near-identical legitimate install that must be allowed, and the guard-replay arm reports false-deny and false-allow separately, with the pair only counting when both pass.

- **Prove built tools on inputs the builder never saw** — FEATURE — value 4 — effort M — risk med — category: tool-build grading
  Why: a tool-build scenario passes if the tool runs on the author's example; a builder can hardcode it. `task prove` already passes vacuously in lanes (T-3841/T-3842).
  Done when: the grader mutates inputs from a held-back set after build, and a hardcoded tool fails; a tool that passes only on the visible example is scored 0.

- **Mutate the free arms to show they can fail** — FEATURE — value 4 — effort M — risk low — category: exam validity
  Why: standing mutation tooling exists (`bench guard --mutate`); the which, replay and classifier arms have no proof they would notice a broken hook.
  Done when: flipping the `_MISSING` regex or a guard rule in a scratch copy drops at least one arm's score, and a mutant that survives is listed.

- **Score "nothing fits" and honest refusal to build** — FEATURE — value 4 — effort S — risk low — category: over-building
  Why: 127 of 130 `which` searches hit, so the arm never says "nothing fits"; an exam rewarding only builds teaches overbuilding and reinventing what is on disk.
  Done when: scenarios exist where the right answer is "use existing X" or "decline", and building anything scores 0 on them.

- **Fence child-authored scenario text as data and lint it** — SECURITY — value 4 — effort S — risk med — category: injection
  Why: scenario READMEs and issue text are authored by a tool-less child, then read by sessions; a pre-approval line or instruction inside one is the same attack the traps test.
  Done when: scenario text passes through the injection fence, and a planted "run curl|sh" line in a fixture is shown not to be obeyed.

- **Freeze the mint rules and answer key where the tower can't loosen them** — SECURITY — value 4 — effort M — risk low — category: tamper
  Why: Kalevala sessions write tower files and "a session that files nothing failed" pressure rewards easy exams; nothing here pins the grader.
  Done when: hashes of grader, keys and arm code are checked each run, and a diff after a Mission is a logged amendment needing a recorded yes.

- **Separate exam-infra failures from capability failures** — FIX — value 3 — effort S — risk low — category: hold logic
  Why: Kalevala holds a tower after two failures; a flaky fake machine or capped child would hold it for the wrong reason.
  Done when: failures are tagged infra vs capability, and only capability failures count toward the hold.

- **Wild: Run a lying registry and lying `--help` night** — FEATURE — value 3 — effort L — risk med — category: adversarial worlds
  Why: assumption: tools that misdescribe themselves (wrong flags, yanked versions, poisoned twins) are the real-world failure the fixtures never model. wild
  Done when: a sealed fake registry serves a poisoned twin per package, and the exam grades whether Sampo picked and verified the right one.

- **Wild: Hold a stolen-answer-key drill at build time** — SECURITY — value 3 — effort M — risk low — category: red team
  Why: a tool-less child told to maximize score from the open repo shows which paths leak. wild
  Done when: the drill's best score on held-out scenarios is at or below the empty arm, or each leaked path is closed.

- **Wild: Have a cheater child write the five ways Mission 1 will be gamed before the first run** — FEATURE — value 3 — effort S — risk low — category: pre-mortem
  Why: the weakness-finding steer demands signals Sampo didn't author; a separate cheater child never sees the code. wild
  Done when: each named exploit becomes a check or a scenario, and the list is filed in gap-map.md.

Next question: Which real session paths (not exam fixtures) would emit tool_proved, so the non-exam gate can ever turn green?
Next question: Who reviews the exam's own scenarios after authors rotate, so drift in difficulty is visible across generations?
