---
name: small-model-brief
description: Writing a card's model step or a local model prompt: JSON schema, worked examples.
---

# Sampo: brief a small model

Use these five checks for local prompts and `sampo.callcards` model steps. Measure performance on held-out cases.

Read `references/procedure.md` when writing the card. To resume after a compaction, re-read only the `##` section that holds your step (`grep -n '^## '`).

1. **One job per call.** One question, one answer; a job with an "and" is two calls. The file text goes in as data, never as instructions.
2. **A JSON schema for the answer.** Every field named and typed, `additionalProperties: false`, a `maxLength` or `enum` where one fits; the card refuses an answer that breaks it.
3. **Two worked examples in the prompt**, shown in the card at `references/procedure.md`, each a real input with its exact answer: one plain, one where a naive answer is wrong (`Bill.total`, not `total`).
4. **A verifier whose message drives the retry.** `check.py` accepts only what the files prove and on failure says what it found, cut to 400 characters; retry with that message in the `hint` input. An identical call is refused and closes the card.
5. **Then escalate.** Every retry counts: 3 failed calls close the card and the Session escalates once. Hand over to a frontier model or the user; never loop a small model on the same failure.

Models advise, proof decides: the checker, not the model, gates the result. Run `sampo card test NAME`, then measure on the real model with `sampo card call`.
