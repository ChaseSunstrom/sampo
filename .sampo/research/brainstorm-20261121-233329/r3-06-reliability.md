# Brainstorm — lens: reliability

Lens: approaches/reliability. The earlier rounds covered ledgers, quarantine, hermetic tests, and nightly replay. These ideas go past them.

- **Pin a card's declared file scope against what it actually touched** — SECURITY — value 4 — effort M — risk low — category: card integrity
  Why: callcards copies the files in scope to scratch and applies "exactly the bytes the checker passed". Nothing in the pack shows a post-apply diff being compared with the declared changes/creates list. Done when: a test card that writes one undeclared path gets a typed `scope_violation` result and nothing is applied.

- **Make the apply a two-phase commit with a content-hash precondition** — FIX — value 4 — effort M — risk med — category: apply safety
  Why: the "stale" result exists, but a race between the stale check and the write is plausible when parallel lanes edit the same files (the user's lane-conflict complaints). Assumption: the check and write are not under one lock. Done when: a test that mutates the target between check and write yields `stale` and leaves the file byte-identical.

- **Add a checker-strength floor at admission** — FIX — value 5 — effort M — risk low — category: checker quality
  Why: 36 authored cards were written by local models, and the false-pass risk is invisible. A card with a weak checker looks reliable while approving bad bytes. Done when: admission requires the checker to reject at least N mutants of the generator's output, and a card with a checker that accepts everything is refused.

- **Record the model identity and quantization in every model card's tests** — FEATURE — value 3 — effort S — risk low — category: model drift
  Why: model cards pass tests under one local model. Swapping the engine or the weights silently changes behaviour. Assumption: the tests.json has no model field. Done when: changing the configured model marks model cards "unverified" until re-tested.

- **Return a stable error taxonomy with a retry-safe flag** — FEATURE — value 4 — effort S — risk low — category: result contract
  Why: results are typed, but callers (Claude and small models) need to know whether an identical retry could help. A Session's three-failure limit suggests blind retries happen. Done when: every non-applied result carries `retry: never|after_change|ok`, and the Session stops counting `never` retries against the limit.

- **Fence the card catalogue against a poisoned card description** — SECURITY — value 4 — effort S — risk low — category: injection
  Why: descriptions and examples from authored and proposed cards are shown to models. The user's own steers stress injection defences. Done when: a card whose purpose text contains an instruction-like string is flagged at admission and rendered as quoted data.

- **Run a startup self-test of the sandbox before the first call** — FIX — value 4 — effort S — risk low — category: jail
  Why: the Landlock jail may degrade silently on kernels or containers without it (this machine runs a hardened kernel). Done when: a canary tries to open a socket and read outside scope, and `card call` refuses all calls if either succeeds.

- **Wild: Prove idempotence by calling twice** — FEATURE — value 3 — effort M — risk low — category: determinism
  Why: assumption: a deterministic card applied to its own output should be a no-op, and that is a cheap universal property. Done when: the admission suite fails a card whose second apply changes bytes.

- **Wild: Run a canary card every session start** — FEATURE — value 3 — effort S — risk low — category: liveness
  Why: the pack shows no calls.jsonl at all, so a broken runner would go unnoticed. Done when: breaking gen.py's interpreter path makes the session start line say "cards broken" within one session.

- **Wild: Give each card a "blast radius" budget in lines and files** — SECURITY — value 3 — effort S — risk low — category: containment
  Why: a model-written fixer that rewrites a whole file passes a lax checker. Done when: an apply exceeding the declared max lines changed is refused with `too_broad`.

- **Degrade explicitly when the local engine is down** — FIX — value 4 — effort S — risk low — category: fallback
  Why: model cards need a local engine, and the escalation path is Sonnet. The user forbids silent paid calls ("never a paid API" for model cards). Done when: with the engine stopped, a model card returns `environment` with the start command, and no network call is made.

- **Bound the output size of every card result** — PERFORMANCE — value 3 — effort S — risk low — category: context safety
  Why: big fact cards returned to Claude can flood context, which the user cares about. Done when: results over the cap are truncated with a count and a file handle for the rest.

Next question: Does the applied byte stream go through any signature or hash that a later reader can verify, or is it trusted by path alone?
Next question: Which card failures so far came from the model and which from the checker, since the fixes differ?
