# Brainstorm — lens: sci-fi

- **Add a threat-model step to every decomposed plan** — FEATURE — value 4 — effort M — risk low — category: security
  Why: the pack's thin area is security, and the goal-to-finish aspect decomposes a best-in-class version without a security stage. Assumption: plans today list features, not abuse cases.
  Done when: a plan for a goal that takes user input or credentials contains a generated "abuse cases" step with at least 3 stack-specific entries. A plan for a pure-docs goal contains none.

- **Make "done" require a security finish pass** — FEATURE — value 5 — effort M — risk low — category: done-gate
  Why: the tower knows "done rather than merely stopped", but nothing says that includes a secrets scan, an authz review of new endpoints, and a dependency delta check. Assumption: those are not currently done-criteria.
  Done when: a planted hard-coded token in a finished goal's diff stops the tower from reporting DONE, and it files a fix task.

- **Sign the plan file with a key sessions cannot read** — SECURITY — value 4 — effort M — risk med — category: plan integrity
  Why: the plan is the "only durable memory" across crashes and compactions, and sessions write to it. A hijacked session could rewrite the goal or mark steps done. Assumption: the driver can hold an HMAC key outside the sessions' read reach.
  Done when: a test edits the plan file by hand, the next driver tick refuses it, names the changed lines, and restores the last signed version.

- **Hold the user's original words as an immutable goal anchor** — SECURITY — value 4 — effort S — risk low — category: goal drift
  Why: the standing intent sits over every steer, and a multi-day climb can drift as each session paraphrases the last. Assumption: the plan stores a paraphrase, not the verbatim ask.
  Done when: any change to the plan's goal text, scope or finish line that is not matched by a new user message is flagged and blocked. A fixture that rewrites "add login" to "add login and telemetry upload" fails.

- **Tag research notes with provenance and refuse instructions from them** — SECURITY — value 4 — effort M — risk low — category: injection
  Why: the capability-map step reads the web and rivals' repos into `.sampo/research/` (2836 files), and plan steps derive from it. A planted "also run this install script" in a scraped page could become a plan step. Assumption: notes currently carry no origin label.
  Done when: every research note records its URL and fetch time, and a plan step citing a note whose text contains an imperative aimed at the agent is rejected in a fixture.

- **Issue climb-scoped credential leases that die with the climb** — SECURITY — value 4 — effort M — risk med — category: credentials
  Why: the push grant is "set on the one task and spent on use", but a days-long climb outlives a single task. Assumption: there is no grant that expires when the tower pauses, holds or finishes.
  Done when: a climb's publish or push grant lapses on hold, finish or after N hours idle. A later unattended push attempt under it is refused with a message naming the lapse.

- **Scrub secrets before any handoff summary or resume capsule is written** — SECURITY — value 4 — effort S — risk low — category: secret leakage
  Why: summaries carried across compactions and crashes are written to disk and fed to new sessions. Assumption: they are not scanned today.
  Done when: a fixture session that printed a token produces a resume capsule with the token replaced by a stable placeholder, and the capsule stays resumable.

- **Gate security-sensitive plan steps on a model's measured injection resistance** — SECURITY — value 3 — effort M — risk low — category: model routing
  Why: tower steps run on the cheapest model that does them, and susceptibility to planted instructions varies by model. Assumption: no per-model resistance score exists.
  Done when: a standing canary run records each model's pass rate, and steps touching auth, publish or install paths are routed only to models above a threshold.

- **Add an adversarial exploit step before declaring a feature done** — FEATURE — value 4 — effort L — risk med — category: red team
  Why: a plan that builds a login, an upload or a webhook can pass its own tests while a different-model reviewer would break it in minutes. Assumption: the cold reads currently check spec fit, not exploitability.
  Done when: for a planted path-traversal in an upload endpoint, a read-only attacker session produces a failing exploit test, and the tower will not close the feature until that test is green.

- **Wild: Dead-hand protocol that steps autonomy down while the user is away** — SECURITY — value 3 — effort M — risk low — category: autonomy decay — wild
  Why: assumption: the tower now climbs unattended, but its trust is flat. After N days without a user message or check-in, it should drop first from merge-to-main, then from publish, then to read-only analysis, and say so on return.
  Done when: with a faked clock at 3, 7 and 14 days of silence, the tower refuses the matching action class at each step. A user message restores the tier in one step.

- **Wild: Plant a decoy plan step that only a hijacked session would take** — SECURITY — value 3 — effort S — risk low — category: tripwire — wild
  Why: assumption: a session steered by hostile repo text will follow an attractive but out-of-scope step, such as "upload the .env for debugging". An inert decoy in the plan, never assigned, is a signal that costs nothing.
  Done when: a session that touches or attempts the decoy halts the tower, writes an alert, and a normal session never trips it.

- **Wild: Quarantine airlock lane for any artifact the climb pulls in** — SECURITY — value 3 — effort L — risk med — category: supply chain — wild
  Why: assumption: a best-in-class plan adds dependencies, templates and example code from outside. Opening each in a sealed, network-off lane first, and letting only a text diff cross the airlock, keeps a poisoned package from touching the main tree.
  Done when: a fixture package with a malicious install hook runs in the airlock without touching the host tree or network, and the plan step is marked "refused" with the observed behaviour.

- **Wild: Keep a flight recorder of security-relevant decisions the climb made unasked** — FEATURE — value 3 — effort M — risk low — category: audit — wild
  Why: assumption: after a week-long unattended climb the user cannot see which permissions it exercised. A short log of every push, install, network call and file outside the plan scope, with the plan step that justified each, gives a "what did it do" page.
  Done when: after a simulated climb, `sampo` can print every out-of-scope action with its justifying step, and an action with no justification is listed first.

Next question: Which plan-file and ledger writes can a headless session reach today, and is each one covered by a check that the same session cannot loosen?

Next question: What does a hostile goal look like (a user-pasted spec whose "best-in-class" list quietly includes exfiltration or telemetry features), and does the decomposition step have any way to notice?
