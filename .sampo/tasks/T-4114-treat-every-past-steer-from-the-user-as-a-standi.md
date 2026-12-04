---
id: T-4114
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-10T14:26:30Z
updated: 2026-11-26T01:49:29Z
steer_method_rate: 0.218
batched_in: T-6606
---
# Treat every past steer from the user as a standing rule. Audit all of them (session…
## Raw request
> how come the other models are big and still suck? how big would this model be? and its architecture? also you can train on JARVIS, I will also want you to look through every steer I did, and why sampo never saw it or fixed it without me having to say something, and more
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat every past steer from the user as a standing rule. Audit all of them (session history, corrections, redirects, repeated complaints, "you should have..." remarks), not just the latest, and list each as its general pattern rather than the one instance.
- For each steer, find out why Sampo didn't catch or fix it unprompted. Name the cause: a missing check, a rule never captured, a gate that passed too easily, a plan step that skipped it, or a verification that didn't cover that surface.
- Fix each cause at the source. Add or tighten the rule, check, test, prompt, or gate so Sampo detects and corrects that class of problem on its own. Don't fix only the one case the user pointed out.
- Cover every surface a steer touches: code, tests, docs, configs, prompts, and the measures that would show a regression. Don't stop at one file or one place.
- Prove each fix. Add a concrete check that fails without the fix and passes with it, and report which steers are now covered, which are only partly covered, and which are still open.
- Look beyond the listed steers ("and more"). Search for sibling failures of the same kind that the user hasn't yet noticed or stated, and fix those too.
- Training on JARVIS is authorized, so use JARVIS data as training or tuning input for the above. Keep it within JARVIS and within the stated budget. Check the data first and record what was used and why.
- Anything outward-facing, destructive, irreversible, or beyond the JARVIS grant (publishing data, deleting or overwriting artifacts, spending past budget, touching other systems) stays behind explicit user approval.
- Answer the model questions directly. Explain why large models can still perform poorly (data quality, objective mismatch, weak post-training and evaluation, missing task-specific feedback, and scale not fixing those). Then give a concrete recommendation for this model's size and architecture, with …
- Report faithfully. Say what was found, what was fixed, what was skipped, and what failed, with the evidence.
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
- 2026-11-10T14:26:30Z created
- 2026-11-26T01:49:29Z batched into T-6606
## Follow-ups captured
