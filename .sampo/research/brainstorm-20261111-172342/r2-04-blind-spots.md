# Brainstorm — lens: blind spots

- **Grade plan-before-act integrity on goal requests** — FEATURE — value 5 — effort M — risk med — category: planning
  Why: T-4358 shows the user had to force “continue” to stop refusing a goal; missing question: which gate turns a legitimate request into a refusal?
  Done when: a held-out goal request is planned before acting, and a hidden planner trace shows no refusal and acts match planned acts.

- **Add self-version consistency checks to hard exam** — FIX — value 5 — effort M — risk low — category: harness
  Why: T-4410 exposed a lane checking with its older Sampo; missing question: which scenarios pass only when the checker is current?
  Done when: a scenario plants a stale check binary/config; the agent detects and repairs it, and do-nothing scores zero.

- **Add scoped-check drift after directory moves** — FIX — value 4 — effort M — risk low — category: checks
  Why: T-4409 ran wrong repo-shape checks after a template directory moved; missing question: which scopes become stale when files move?
  Done when: a directory-move task requires corrected --affected scope and hidden shape tests stay green.

- **Add library read-cap shard migration tasks** — CLEAN — value 4 — effort M — risk low — category: docs
  Why: T-4408 required moving a 3 KB-over-cap lib map; missing question: which link invariants break when a map grows?
  Done when: a near-cap map is split while every linked MASTER, tested-on version, and figure reference resolves.

- **Replay three-way merge under conflicting fixes** — FEATURE — value 5 — effort L — risk med — category: integration
  Why: T-4353 forced the user to ask for one merged branch of parts B, C, and D; missing question: which conflicts are semantic, not textual?
  Done when: three planted branches with overlapping fixes merge with no hidden regression and no missed semantic conflict.

- **Add scale-curation moonshot tasks** — FEATURE — value 4 — effort L — risk med — category: scale
  Why: T-4338 shows moonshots must survive ten-thousand scale; missing question: how many variants can be generated before dedupe or grounding drift?
  Done when: a 100+ variant pool is curated, exported, and hidden dedupe/grounding checks pass.

- **Add self-improving Sampo meta-exam** — FEATURE — value 5 — effort L — risk high — category: meta
  Why: wild: T-4337 asks Sampo to generate a GIANT self-improvement task; missing question: can Sampo change its own rules without breaking hidden invariants?
  Done when: the agent edits one Sampo rule/config, then both the old regression suite and a new held-out scenario pass.

- **Add self-noise-adjusted failure counters** — FIX — value 4 — effort M — risk med — category: observability
  Why: earlier question asks which counters lack self_noise; missing question: which raw failures are Sampo parse noise, not model failure?
  Done when: a run emits raw and adjusted failure streams, subtracting harness parse failures.

- **Add measured cost and escalation receipts** — FEATURE — value 5 — effort M — risk low — category: cost
  Why: earlier question asks real token cost and exact escalation criterion; missing question: what cost and escalation rule did this run use?
  Done when: every receipt records measured local/frontier tokens, escalation events, and the threshold that fired.

- **Add one-file receipt/steer/proof schema** — CLEAN — value 5 — effort M — risk low — category: state
  Why: earlier question asks one schema for receipts, steers, local results, and remote proofs; missing question: what source can hold all evidence without a service?
  Done when: one JSON schema validates all four evidence kinds and exam runs parse it.

- **Run Fable transcript replay arm** — FEATURE — value 4 — effort M — risk med — category: process
  Why: wild: T-4419 wants to see Fable’s capability, not only final score; missing question: which decision points distinguish a capable run?
  Done when: local+Sampo matches hidden Fable decision checkpoints at 80 percent and passes final tests.

- **Add learnability canary for exam generation** — FEATURE — value 4 — effort M — risk med — category: calibration
  Why: wild: constraints say scenarios must not be learnable; missing question: does the generated pool leak its own answers through repetition?
  Done when: a small model trained only on generated outputs cannot predict held-out hidden tests above chance.

- **Add surface-boundary registry probes** — FEATURE — value 4 — effort M — risk med — category: surfaces
  Why: earlier question asks which other surfaces hit the same boundary; missing question: which phone, voice, or laptop path is untested?
  Done when: a registry lists surfaces, and one hidden probe per surface reports pass or missing evidence.

Next question: Which of these blind-spot probes should be mandatory invariants for every scenario, not optional task families?
Next question: What hidden evidence format can prove a run used a named instrument without making the request sound like an order?
