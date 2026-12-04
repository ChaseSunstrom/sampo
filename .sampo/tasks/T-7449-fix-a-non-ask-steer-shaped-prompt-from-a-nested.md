---
id: T-7449
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-27T19:39:19Z
updated: 2026-11-29T23:27:55Z
asked: derived
inferred_deps: [T-4845]
inferred_why: T-4845: named in its request
batched_in: T-8421
---
# FIX: a non-ask steer-shaped prompt from a nested claude is signed headless=False, so a…
## Raw request
> FIX: a non-ask steer-shaped prompt from a nested claude is signed headless=False, so a steer can quote it (T-4845 adversary MEDIUM). hooks.py:3317-3318 computes headless only when _could_be_quoted matches userwords.find; test_hooks.test_a_prompt_that_matches_nothing_never_walks_the_processes pins that as a contract, so the fix reopens it: the flag on every prompt costs a /proc walk and typed_refuse listing per prompt. Repro first: a nested session types 'From now on every coverage cell names its test file' (no ask verb), then a steer quotes it; expect the steer refused. Options: flag every person prompt (cost), or refuse quotes from nested prompts at quote time (no per-prompt walk). Choose in the brief.
## Interpretation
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
- 2026-11-27T19:39:19Z created
- 2026-11-29T23:27:55Z batched into T-8421
## Follow-ups captured
