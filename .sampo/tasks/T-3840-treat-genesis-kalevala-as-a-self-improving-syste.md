---
id: T-3840
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T04:47:51Z
updated: 2026-11-26T01:49:23Z
steer_method_rate: 0.218
batched_in: T-6595
---
# Treat genesis/kalevala as a self-improving system. While building any part of it, also…
## Raw request
> and that's partly why I wanted to do genesis/kalevala, so everything can recursively self improve, and keep improving its own framework and process while being made, in every aspect, knowing everything, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat genesis/kalevala as a self-improving system. While building any part of it, also improve the framework and process that build it, not only the product.
- After each unit of work, find what was slow, wrong, repeated or missing, then fix the cause in the framework (rules, templates, checks, tooling, docs). Don't just patch the instance.
- Make the improvement in the same pass, not as a suggestion. Record each one with the problem it fixed and the evidence that it helped.
- Cover every aspect: code, tests, docs, planning, review, build and release process, tooling, and the improvement loop itself.
- Keep a complete, current knowledge base of the system: decisions and their reasons, architecture, conventions, failures and lessons. Update it whenever the work changes what is true, and remove or correct entries that have gone stale.
- Before starting work, read that knowledge and apply it. Check that new work doesn't repeat a mistake that has already been recorded.
- Make each improvement checkable. State the expected effect and verify it with a test, a measure or a before/after comparison. If a change gives no measurable gain or makes things worse, revert it and say so.
- Apply the loop to its own machinery. Periodically review whether the improvement process is finding real problems, and change it if it isn't.
- Keep improvements consistent across all surfaces. When a rule or process changes, update every place it appears (docs, tests, templates, scripts) so nothing contradicts it.
- Make framework changes reversible and visible: small, recorded steps that can be undone.
- Ask the user before anything outward-facing, destructive or irreversible. That includes publishing, deleting data, changing external services, spending money, and loosening safety checks or the user's own rules. Self-improvement doesn't grant that authority, and the loop must not widen its own perm…
- Report honestly what improved, what failed and what was skipped, without overstating "knowing everything". Name known gaps in the knowledge base explicitly.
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
- 2026-11-08T04:47:51Z created
- 2026-11-08T05:12:55Z applied: direction §0 names Genesis/Kalevala the engine (recursive self-improvement of product and process, every aspect, complete self-knowledge); found Kalevala dead since 2026-11-06 (every tower failed its first step; the night stopped before its rounds): T-3841 and T-3842 fix both, T-3843 (urgent) drives the towers' session steps; the standing-rule check goes in sampo decide once T-3843's climb measure lands
- 2026-11-26T01:49:23Z batched into T-6595
## Follow-ups captured
