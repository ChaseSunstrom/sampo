---
id: T-3735
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T22:16:44Z
updated: 2026-11-30T02:45:28Z
steer_method_rate: 0.218
done_in: T-6656
---
# When the work involves panel types (the panels in the UI, dashboard or layout the user…
## Raw request
> also you can come up with more panel types too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When the work involves panel types (the panels in the UI, dashboard or layout the user has been describing), extend the set on your own judgment. Don't wait for each new type to be named or approved.
- Pick new types that fit the product's purpose and complement the existing ones. Skip near-duplicates of a type that already exists, and skip speculative types that no user need supports.
- Study how the existing panel types are defined, registered, configured, rendered, and tested. Make each new type follow those same conventions, naming, and structure.
- Build each new type completely, covering every surface an existing type touches: its implementation, registration or discovery, config or schema and defaults, validation, empty, loading and error states, styling and theming, accessibility, and any serialization or persistence.
- Add tests for every new type, covering its normal behavior and its edge cases. Run the full suite plus type-check and lint, and fix any regressions before reporting done.
- Update docs, examples, sample or default layouts, and any changelog or type listing so the new types are discoverable and match the code.
- Keep existing panel types and their behavior unchanged unless a change is needed for a shared abstraction. If one is, say so explicitly.
- Act rather than advise: implement the new types, then report concisely what you added, why each is useful, and how you verified it. Report honestly any test that failed or any step you skipped.
- Don't add new dependencies, make network or external-service calls, publish, or deploy, and don't delete or overwrite existing files without the user's grant. Keep new types local, additive and reversible.
- If a new type's design would involve a real tradeoff or a break from the established architecture, make a recommendation and flag it. Don't silently pick an unconventional approach.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T22:16:44Z created
- 2026-11-26T01:50:08Z batched into T-6656
- 2026-11-30T02:45:28Z done in T-6656 (batch)
## Follow-ups captured
