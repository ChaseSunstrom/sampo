# Brainstorm — lens: grid

Grid axes: surfaces {web Board, CLI/`sampo` verb, hook/session loop, local-model lane, remote box (JARVIS), unattended run} × actors {user, frontier agent, local agent, other agents, unattended}. Cell = surface × actor; I cross it with one failure mode (missing/wrong/slow/unsafe/unclear). Ideas are NEW vs the slate: I avoid “pre-verify done,” “cost-per-task number,” “promise ledger,” “local best-of-N,” and the forecast/ghost ideas already listed.

- **Replay the user's 2nd message before acting** (FIX) — value 5 — effort S — risk low — category: agent×reply
  Why: session-finding: ~70% of steers were repeats; T-4157: one “fixed” claim survived 10 re-asks. Every reply must be run through “what does the user say next?” and patched before send. Distinct from the reply-ghost list in that it targets the *re-ask* failure, not first-reply.
  Done when: a unit test replays the last 50 real re-asks; ≥80% would have been preempted.

- **One “reasoning trace” panel replaces 5 of the Board's 9** (CLEAN) — value 4 — effort M — risk low — category: web×agent
  Why: pack: Board has 9 panels but the reasoning gap is the complaint; “exists but not effective.” Collapse panels into: running / next / *what the agent is thinking* (live trace of pre-verify, class-generations, cost).
  Done when: `sampo watch --web` renders ≤4 panels on a real snapshot; a test asserts no panel duplicates a panel from the old 9.

- **`sampo next` as the only loop verb; everything else is a sub-call** (CLEAN) — value 5 — effort L — risk med — category: CLI×agent
  Why: pack: many verbs (next, drive, ask, focus, pause, ship, decide) — user had to learn them; “do less” class. Collapse the loop to one verb with sub-commands.
  Done when: README quick-start uses only `sampo next`; a `sampo --list-verbs` audit shows ≤6 top-level.

- **Local-model “reasoning compiler” as a cached artifact, not a prompt** (FEATURE) — value 4 — effort M — risk med — category: local-model×agent
  Why: session-finding: small models must reach frontier on real work, cheap. Distil the *structure* (decomposition, verifier, scaffold) into a versioned, replayable artifact per task-class — distinct from “distil traces into prompt.”
  Done when: a task-class runs 10× on local with the compiler; pass rate ≥ 80% of frontier on the same held-out set.

- **Remote box as a first-class “probe” before any “shipped” claim** (FEATURE) — value 4 — effort M — risk low — category: remote×unattended
  Why: T-4116: JARVIS fixed a bug the user had reported here; the remote is not checked before “shipped.” Before `sampo ship`, run the same test on the sibling box.
  Done when: `sampo ship` on a task that exists on JARVIS fails if JARVIS's copy is red; a test covers the red case.

- **Idle-time “steer regression replay” — run yesterday's session on a local model** (FEATURE) — value 4 — effort M — risk med — category: unattended×local
  Why: session-finding: 573 messages mined; the 70% repeat rate is the metric. When idle, Sampo replays the last 24h on a local model and counts how many steers its own mechanisms would have prevented — distinct from “chaos-on-idle” because it's regression, not attack.
  Done when: a nightly job produces a “steers prevented” number; a test asserts the number is ≥0 and logged.

- **Guard parse-failures are a separate counter, never in the risk budget** (FIX) — value 5 — effort S — risk low — category: agent×session
  Why: T-4162: 98/146 blocks were parse-gaps, not dangers; risk budget counted them. Split the counters.
  Done when: a unit test with 100 parse-fail + 6 real dangers shows risk = 6, not 106.

- **`sampo pause --until` is a state machine, not a flag** (FIX) — value 4 — effort S — risk low — category: CLI×agent
  Why: T-4165: pause didn't lift; user had to type it. A state machine with a self-clearing condition.
  Done when: `sampo pause --until 01:00` lifts at 01:00 with no user input; a test covers the lift.

- **Classify every re-ask as “miss” vs “status-poll” before responding** (FIX) — value 5 — effort S — risk low — category: agent×reply
  Why: session-finding: 70% of steers were repeats; the agent can't tell if the user is checking or correcting. Classify, then act (evidence vs re-answer).
  Done when: a unit test with 50 re-asks classifies each; ≥90% accuracy vs a labeled set.

- **wild — The user's 573 messages become a regression test suite for every new mechanism** (FEATURE) — value 5 — effort M — risk med — category: agent×user
  Why: session-finding: the user's messages are the ground-truth dataset. Every new mechanism must pass “would it have prevented steer #k?” for a random sample of 20.
  Done when: a test runner replays 20 random past steers on a new mechanism; fail if it would not have preempted.

- **wild — Sampo files its own “I was wrong” task the moment a user message contradicts its last claim** (FEATURE) — value 5 — effort M — risk med — category: agent×user
  Why: T-4157: “fixed” claimed, user said it was broken 10 times. The agent should file a task, not wait.
  Done when: a test simulates a contradiction; Sampo files a task with the contradiction in the brief.

- **wild — The “steer entropy” as a complexity proxy: high-entropy → frontier, low-entropy → local** (FEATURE) — value 4 — effort M — risk med — category: agent×routing
  Why: session-finding: cost and speed matter; not every task needs frontier. Measure the entropy of the user's steer sequence; route accordingly.
  Done when: a routing test with high-entropy and low-entropy sequences routes to frontier and local respectively; a cost report shows the split.

- **wild — “Trust decay” detector: same steer-class 3× in 7 days → meta-task** (FEATURE) — value 5 — effort M — risk low — category: agent×user
  Why: session-finding: the same class of steer recurring means the mechanism failed. File a meta-task to find why.
  Done when: a test with 3 steers in 7 days of the same class triggers a meta-task; a report names the mechanism.

- **wild — The “absence of a steer” is a signal: task that historically generated steers completes with zero → flag** (FEATURE) — value 4 — effort M — risk med — category: agent×unattended
  Why: session-finding: a task that always generated steers suddenly doesn't is suspicious (maybe the mechanism is broken, not the task). Flag it for review.
  Done when: a test with a historically-steer-generating task completing with zero steers flags it; a report names the flag.

- **wild — “Steer latency” as a first-class metric: time from user message to Sampo's next action** (FIX) — value 4 — effort S — risk low — category: agent×user
  Why: session-finding: idle until told “continue” is a failure; measure the latency. If it's >X, the agent is not “thinking.”
  Done when: a test with a user message and a 10s delay shows the latency metric; a report flags it.

Left empty: web×user (the Board is a monitor, not a control; “do less” covers it), CLI×user (the user doesn't type verbs often; “one verb” covers it), hook×local-model (no evidence local models run in hooks; assumption), remote×user (the user doesn't type on the remote; “remote as probe” covers it), unattended×user (no user in the unattended loop; “idle-time replay” covers it).
