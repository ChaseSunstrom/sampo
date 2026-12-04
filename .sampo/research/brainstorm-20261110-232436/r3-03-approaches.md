# Brainstorm — lens: approaches

Lens: **approaches** — every distinct way to solve what the user asked, each with its trade-off, best first.

The user asked for massive gains in thinking, foresight, speed, cost — but not more lists, more detectors, or more frontier turns. The hard limits are: no setup, cheap (local model or one short self-question), and measurable per-steer. Below are distinct *ways* to get there, ranked by how directly they close the gap between "exists" and "effective."

- **Replay-the-reply as the single pre-send gate** — FEATURE — value 5 — effort M — risk med — category: verification
  Why: The session found that "fixed" without looking at the real thing was the largest steer root (54 steers). Rather than a new detector, reuse the reply itself: before sending, a local model reads the last claim and replays the exact command or UI probe that would confirm it. If it fails, the claim is not sent. This is one mechanism, not a chain.
  Done when: a unit test sends a fake "fixed" claim with a broken probe; the gate withholds it and files a near-miss task.

- **One self-question, no frontier turn** — CLEAN — value 5 — effort S — risk low — category: cost
  Why: The user said "cheap" and "not more frontier-model turns." Every pre-action check currently risks a Sonnet call. Replace every such check with a single Haiku or local-model question: "Given this action, what is the one thing that would make the user say 'you didn't check that'?" One short self-question, cached per task, never a frontier turn.
  Done when: `sampo next` on a green queue completes a task with zero Sonnet calls and the self-question log shows one line per task.

- **Steer-class index as a one-file memory, not a hook chain** — CLEAN — value 4 — effort M — risk low — category: memory
  Why: Steers currently live in a hook chain that misses mid-turn messages (T-4161) and drifts. Collapse all steers into one append-only file, `steers.md`, with a `sampo steer` verb that reads it at every decision point. No hooks, no chain, no mid-turn gap. The file is the single source of truth.
  Done when: a mid-turn correction is typed, and the next `sampo next` reads `steers.md` and applies it without a hook firing.

- **Local-model best-of-N as the default executor for S/M tasks** — FEATURE — value 5 — effort L — risk med — category: local-model
  Why: The user wants local models to reach frontier results on real work. Rather than a fallback, make local best-of-N the default for S/M tasks: run N=3 local attempts, keep the best via a hard verifier (tests pass, no new lint errors). Frontier model only if the verifier fails all N. This cuts cost per task by an order of magnitude for the common case.
  Done when: a benchmark of 10 S/M tasks shows local best-of-N passes the verifier on ≥80% with zero frontier calls, and cost per task is <10% of frontier-only.

- **Cost-per-task as a live number, not a dashboard** — FEATURE — value 4 — effort S — risk low — category: cost
  Why: The user asked for efficiency and cost improvements, but there is no per-task cost number in the reply. Add one line to every `sampo next` reply: `Cost: $X.XX (local: $Y, frontier: $Z)`. No dashboard, no panel, one line. The user sees the number and knows if a task is expensive.
  Done when: the next `sampo next` reply on any task includes a cost line with both local and frontier breakdown.

- **Do less: collapse the 13-capability grid into 3 load-bearing ones** — CLEAN — value 4 — effort M — risk med — category: complexity
  Why: The coverage grid is 13 capabilities × surfaces × stages. The user said "massive improvements in all areas" but also "not just simple things." The grid is a list, not a mechanism. Collapse it into 3: **think** (pre-action reasoning), **verify** (live probe before "done"), and **foresee** (predict the next steer). Every capability maps to one of these three. This is a subtraction that makes the remaining capabilities sharper.
  Done when: `coverage.md` has 3 rows, not 13, and every existing capability is tagged with one of the three.

- **Reuse: the guard *is* the reasoning preflight** — CLEAN — value 3 — effort S — risk low — category: reuse
  Why: The guard already parses every command and refuses dangerous ones. It is a preflight. Rather than a new reasoning layer, extend the guard's refusal to include "why" and "what would the user notice." The guard becomes the thinking layer, not a separate one. This is the cheapest possible path: reuse what exists.
  Done when: a guard refusal on a real command includes a one-line "the user would notice X" in the refusal message.

- **wild — Invert the burden: Sampo proves its silence** — FEATURE — value 5 — effort L — risk high — category: wild
  Why: The user said "I shouldn't even need to send this message." Instead of Sampo predicting the user's next message, invert it: Sampo must prove that its last reply did *not* require the user to say anything. A local model reads the reply and asks: "What would the user have to type to be satisfied?" If the answer is non-empty, the reply is incomplete and Sampo must act before sending. This is a "silence proof," not a forecast.
  Done when: a unit test sends a reply that says "done" without a probe; the silence proof withholds it and forces the probe before the reply is sent.

- **wild — Sampo files its own "I was wrong" task the moment a user message contradicts its last claim** — FEATURE — value 5 — effort M — risk med — category: wild
  Why: The session found that the agent already had what it needed in 97% of cases. When the user contradicts a claim, Sampo should immediately file a task: "I said X at time T, the user said Y at time T+1. What did I miss?" This is not a steer; it is a self-filed regression. It makes the contradiction a first-class event, not a correction.
  Done when: a unit test sends a user message that contradicts the last claim; Sampo files a task with the claim, the contradiction, and a link to the session.

- **wild — Sampo runs a shadow twin that only objects** — FEATURE — value 5 — effort L — risk high — category: wild
  Why: The user wants Sampo to think through problems before acting. Rather than a pre-action check, run a shadow twin: a local model that reads every reply and only objects. It does not propose, does not fix, only says "this is wrong because X." The user sees the objection before sending. This is a second mind, not a first. It is cheap (local model, one read per reply) and catches what the primary model misses.
  Done when: a unit test sends a reply with a subtle error; the shadow twin objects with a one-line reason before the reply is sent.

- **Forensics-first: replay the session before proposing any fix** — CLEAN — value 4 — effort S — risk low — category: method
  Why: The session found that the agent already had what it needed in 97% of cases. Before any fix, replay the session: read the user's messages, the agent's replies, and the commands run. Identify what was already available. This is not a new mechanism; it is a method. It prevents the "new detector" trap.
  Done when: `sampo fix` on any task starts with a 3-line "what was already there" summary from the session replay before any code change.

- **wild — Sampo predicts the cost of a task before starting it, and the user can veto** — FEATURE — value 4 — effort M — risk med — category: wild
  Why: The user asked for cost improvements. Rather than reporting cost after the fact, predict it before the task starts. A local model reads the task and estimates: "This will take N local turns, M frontier turns, $X." The user sees the estimate and can veto or accept. This makes cost a decision, not a surprise.
  Done when: `sampo next` on any task shows a cost estimate before the task starts, and the user can type "veto" to skip it.

- **Do less: cut the frontier model from the common path entirely** — PERFORMANCE — value 5 — effort L — risk high — category: cost
  Why: The user said "not more frontier-model turns." The common path for S/M tasks is: local model best-of-N → verifier → if fail, frontier model. The frontier model is only called on failure. This is a hard limit: the frontier model is never the default. It is a fallback, not a path. This cuts cost per task by an order of magnitude for the common case.
  Done when: a benchmark of 20 S/M tasks shows zero frontier calls on ≥80% of tasks, and the average cost per task is <20% of the current frontier-only cost.

- **One state machine for pause/stop/hold, self-clearing** — FIX — value 4 — effort M — risk low — category: CLI
  Why: T-4165: `sampo pause --until` needed the user to lift it. The pause is a flag, not a state. Make it a state machine: `sampo pause --until TIME` sets a state that clears itself when TIME is reached. No user action needed. This is a fix, not a feature.
  Done when: `sampo pause --until 1am` is set, and at 1am the session resumes without the user typing anything.

- **wild — Sampo forgets on purpose: a "fresh eyes" mode that clears context on a new task** — FEATURE — value 4 — effort M — risk med — category: wild
  Why: The session found that standing preferences were not applied at the moment of a decision. Context carries old decisions into new ones. A "fresh eyes" mode: on a new task, clear the session context and re-read only the standing steers and the task. This prevents old context from biasing new decisions. It is a deliberate forgetting, not a bug.
  Done when: `sampo next` on a new task shows "fresh eyes" in the reply, and the session context is cleared before the task starts.

Next question: What is the cheapest local model that passes the hard verifier on S/M tasks at ≥80% without a frontier fallback, and is it already on the box?
Next question: Which of the 3 collapsed capabilities (think, verify, foresee) has the most existing code that can be reused without a rewrite?
