# Brainstorm — lens: blind spots

**Blind-spot classes — the question each earlier round should have asked, now asked of the whole project:**
- **Cross-harness/model surface** (T-5885/86/87/96): *Which features did we test only under the Claude Code plugin or only with Claude, when the constraint says any harness and any model must work?*
- **User-words as command** (T-5897): *Which of the user's recurring imperatives should be a deterministic hook-applied command — and which of their words are high-blast enough to gate?*
- **Blast radius / trust keys** (T-5899/900): *Which Sampo sites run a blast operation (kill/rm/write/exec) on a value a stub, model or attacker could set to a sentinel (0, 1, '', `/`, `..`, poisoned env)?*
- **Provenance / scratch** (T-5892): *Which durable surfaces can an auto-generated probe write to, and which must stay human/lead-authoritative?*

**Ideas (best first):**

- **Guard every blast site against sentinel values** — SECURITY — value 5 — effort M — risk low — category: safety
  Why: T-5899/900 — a mocked pid=1 hit `os.killpg` and SIGKILL'd the user's desktop 3×; the fix only covered `kill`. The class: every `os.kill/os.remove/shutil.rmtree/subprocess/open(write)/os.system` site can take a stub/zero/empty/`/`/`..` value and blast the user's system.
  Done when: `sampo blast` enumerates every blast site; a doctor check proves each input is validated against the sentinel set before the op, and the test runner refuses sentinels for every class, not just kill.

- **Register every trust key and prove it's Sampo-set** — SECURITY — value 5 — effort M — risk low — category: safety
  Why: the guard's confinement hole was keyed on payload `cwd` — a value the model/payload sets. The class: every security decision keyed on a settable value (cwd, pid, HOME, PATH, env, claimed-cwd) is a hole until proven Sampo-authoritative.
  Done when: a trust-key register lists each key per decision; a test fails if a key is sourced from payload/model/env rather than from Sampo or double-checked.

- **Run the full lifecycle under every harness, require identical verdicts** — FEATURE — value 5 — effort L — risk med — category: generality
  Why: the constraint says any harness (sampo code headless, opencode, Gemini, Aider), but only the Claude Code plugin is really tested; headless edits were refused (9/16) — a harness-class failure, not a Sampo bug.
  Done when: a conformance suite runs plan→build→review→accept→close under ≥3 harnesses with byte-identical verdicts; a mismatch files a blind-spot task.

- **Run every stage on the local model and Claude, file the gaps** — FEATURE — value 5 — effort L — risk med — category: generality
  Why: 0 of ~120 lanes ran on a local model; no cards exist for planning, review, accept, triage or log reading — stages assumed Claude-only when a free local model must run them.
  Done when: each stage has a local-vs-Claude pass floor; every stage the local model can't pass is an open gap task.

- **Intercept and grade the user's imperatives at UserPromptSubmit** — FEATURE — value 4 — effort M — risk low — category: control
  Why: T-5897 — "set the self filed tasks to unlimited" was applied by a hook; the class is every recurring imperative that shouldn't burn a Claude turn, graded by blast radius (a number auto-applies; "delete all" gates).
  Done when: a versioned, tested pattern map applies low-blast imperatives deterministically, pauses for confirmation on high-blast ones, and echoes one line ("applied from your words: …").

- **Make the user's words the brake, not just the throttle** — FEATURE — value 4 — effort S — risk low — category: control
  Why: T-5897 grants budget; the missing inverse is the same words *constraining* — "only touch X" as a file fence, "no force push" as a refusal, "stop" as a dead-man.
  Done when: three inverse-word patterns set a live fence/refusal/dead-man for the session and `sampo why` shows the active constraint.

- **Tag every task by creator, quarantine probes** — FIX — value 4 — effort S — risk low — category: hygiene
  Why: T-5892 — a headless `claude -p` probe in a lane wrote "Write scratch probe file a.txt" into the user's queue as if it were an ask.
  Done when: every task carries created-by (user/lead/builder/probe/card/hook); probe- and scratch-created tasks are quarantined; a normalized fingerprint dedups repeats.

- **Guard the authoritative surfaces against probe-writes** — SECURITY — value 4 — effort M — risk low — category: safety
  Why: T-5892 generalizes — any auto-generated probe can leak into a durable surface (tasks, cards, ledgers, budget grants) that must stay human/lead-authoritative.
  Done when: an authoritative-surface list (user tasks, card admission, budget grants) is enforced — a probe/card write to one is refused and logged.

- **Wild: draw the trust-boundary map as a live artifact** — FEATURE — value 5 — effort L — risk med — category: safety
  Why: classes B/C/D are the same shape — a trusted→untrusted crossing (model→file, card→apply, probe→task, words→command, cwd→guard, pid→kill) with no named check; the map makes every crossing a first-class, testable node.
  Done when: the Board renders every crossing with its guard + test, and a doctor check fails if any crossing has no named guard.

- **Wild: sentinel-injection chaos at every boundary** — SECURITY — value 4 — effort M — risk med — category: safety
  Why: the "what would have caught it" for Class C, generalized — inject pid=1, cwd=/, env=poisoned, path=.., model-output=malicious into every blast site and trust key.
  Done when: a nightly job injects each sentinel at every registered site/trust-key and requires refuse/quarantine, never act; any action is a filed failure.

- **Wild: the stranger's-harness exam** — FEATURE — value 4 — effort M — risk med — category: generality
  Why: "prove each gain transfers to a foreign repo" is repos-only; the harness class is untested. A fresh opencode/Gemini/plain-shell run (no `claude` on PATH) exposes the lead-centric assumptions.
  Done when: monthly, one full task runs under a harness Sampo has never tested; every failure auto-files a blind-spot task.

- **Define "red" once and forbid re-deriving it** — FIX — value 5 — effort M — risk low — category: reliability
  Why: answers the earlier-left question — shape tests no lane ran, trunk reds found hours later, `select.md` hand-kept; "red" is an identity key currently derived independently per surface.
  Done when: one `red.md`/verdict is the sole source; close gate, Board, bisect and card checkers all read it; a lint errors on any independent re-derivation.

- **Ship a model-agnostic brief dialect** — FEATURE — value 4 — effort M — risk low — category: generality
  Why: root-cause for "the local harness did no work" — a brief written for Claude may be unparseable by a local model, so the local lane can't even start.
  Done when: a schema'd brief format + validator rejects any brief a local model can't consume; the local lane starts from a valid dialect.

Next question: does the review/accept chore — the one with no non-lead surface (5 audit texts per accept, 2–4 fix rounds) — have any card, hook or harness path at all, or is it structurally lead-only, which is why it's the costliest?
Next question: is `select.md` (the trunk-red blocker) generated from the single red source or hand-kept — and are the other identity keys (green, done, parked) still hand-derived per surface?
