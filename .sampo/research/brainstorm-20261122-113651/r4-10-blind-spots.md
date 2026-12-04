# Brainstorm — lens: blind spots

Earlier-left answer: the smallest schema is actor, origin, grant, artifact, receipt; the most expensive blind spots are activation and provenance, not raw token ceilings.

- **Record activation receipts for every shipped surface** — FEATURE — value 5 — effort M — risk med — category: activation
  Why: T-5885: MCP server existed but was not registered; missed question: does installed mean usable? Now ask each hook/MCP/local role for installed, registered, discoverable, callable, ledgered proof. Missing: install canaries, dead-surface alarms, per-harness discovery.
  Done when: every surface has a signed receipt and `sampo doctor` fails when any receipt is missing or stale.

- **Enforce a per-run actor graph** — SECURITY — value 5 — effort M — risk med — category: trust
  Why: T-5886 and T-5892: cards and probe tasks cross trust boundaries; missed question: who may touch which artifact? Now require actor→artifact→action edges for each run. Missing: undeclared edges, cross-session actors, artifact taint.
  Done when: a run emits its actor graph and any undeclared edge is denied and logged.

- **Bind task IDs to origin-actor-grant hashes** — SECURITY — value 5 — effort S — risk low — category: provenance
  Why: T-5892 and T-5897 show probes and user words can create state; missed question: what authorized this task? Now encode creator actor, origin class, and grant hash in the task ID. Missing: probe-only IDs, grant expiry, malformed-ID quarantine.
  Done when: a task cannot be created or scheduled without a valid origin, actor, and grant hash.

- **Maintain a trust inventory of action-generating inputs** — SECURITY — value 5 — effort M — risk med — category: inventory
  Why: T-5886, T-5897, T-5899: cards, user sentences, and stub pids can all cause actions; missed question: which inputs can become commands? Now list prompts, files, env, cards, and stubs with threat class. Missing: file/env inputs, imported corpora, model outputs.
  Done when: every input class has an inventory row, a canary test, and a quarantine rule.

- **Make local-model roles earn capability tokens** — FIX — value 4 — effort M — risk med — category: local
  Why: T-5896 and 0/120 local lanes; missed question: which local role is safe enough to run unattended? Now require signed tokens per role: router, card writer, reviewer. Missing: token expiry, fallback, quantization pin.
  Done when: a local model cannot run an unattended role without a current capability token.

- **Gate new surfaces on missed-ask class coverage** — CLEAN — value 4 — effort S — risk low — category: release
  Why: MCP registration miss proves install tests are not enough; missed question: which blind-spot classes does this surface cover? Now require activation, origin, grant, provenance, and sentinel tests. Missing: foreign-repo conformance, user docs, rollback proof.
  Done when: CI blocks merge of a new surface until all five classes have passing tests.

- **Run cold-start blind-spot probes on every new repo** — FEATURE — value 4 — effort M — risk low — category: portability
  Why: the user requires any repo/harness; missed question: what does first contact reveal about origin, grants, OS boundaries, and local models? Now probe before the first lane. Missing: foreign harness discovery, local engine availability, default trust assumptions.
  Done when: `sampo bootstrap` returns pass/fail for origin, grant, OS domain, local role, and card registration.

- **Store a policy question for every new user ask** — CLEAN — value 4 — effort S — risk low — category: process
  Why: the T-58xx asks are missed policy questions, not ordinary tasks; missed question: what class of assumption was broken? Now classify each ask into activation, origin, grant, provenance, sentinel, or demand. Missing: recurrence metric, owner, coverage test.
  Done when: every new user-made ask creates one stored policy question and CI reports recurring unasked classes.

- **Issue a trust passport for every run** — FEATURE — value 4 — effort L — risk med — category: provenance
  Why: wild; combine activation, origin, grant, actor graph, and OS domain into one handable proof. Missed question: can the user verify why a run was allowed? Missing: replay, expiry, colleague handoff.
  Done when: `sampo passport RUN` verifies every proof and replay fails on missing or stale evidence.

- **Run ghost-actor audits nightly** — SECURITY — value 4 — effort M — risk med — category: actors
  Why: wild; enumerate actors the user did not name: probe, local model, card, test, stub, OS. Missed question: which actor could fake a user? Now attempt undeclared actions per actor. Missing: file-drop actors, network actors, stale receipts.
  Done when: nightly audit tries at least one undeclared action per actor and all are blocked.

- **Hold a blind-spot canary day** — SECURITY — value 4 — effort M — risk high — category: chaos
  Why: wild; inject the exact missed classes: unregistered surface, probe task, untrusted card, bad pid, untyped grant. Missed question: does the system fail safe when its own blind spots appear? Missing: recovery SLO, tombstones, postmortem tasks.
  Done when: each injected blind spot triggers alarm, quarantine, and an auto-filed task without user action.

Next question: What is the minimal actor/origin/grant/artifact/receipt schema that covers all eight missed asks without duplicating existing conformance tests?
Next question: Which trust boundary currently lacks a ghost-actor canary, and what is its required recovery SLO?
