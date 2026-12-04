---
id: T-10420
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:25Z
updated: 2026-12-03T15:41:59Z
asked: derived
---
# Tell lane workers not to run sampo check and reorder the piped-gate deny so the allowed command is named once
## Raw request
> Tell lane workers not to run sampo check and reorder the piped-gate deny so the allowed command is named once
## Interpretation
Reading 1 (chosen): a sampo run worker and a builder waste about one turn each trying sampo check in a lane (1,250 refused calls in 11 days), so tell the worker up front in serve._prompt and make a piped wide check hit the builder/worker deny (which names the allowed command) instead of the pipe deny that names the refused one. Reading 2 (ruled out): make sampo check print 'gates run at merge' and exit 0 in a lane, because that is a false green.
## Assumptions (confidence)
## Acceptance criteria
- [ ] serve._prompt names plugin/tests/run.py and sampo task finish and says a worker never runs sampo check — verify with `python3 plugin/tests/run.py test_serve -k PromptNamesGateRule`
- [ ] a piped wide check from a builder or worker is denied with the builder message, not the pipe message — verify with `python3 plugin/tests/run.py test_builder_wide_check`
- [ ] the existing pipe deny and builder deny tests stay green — verify with `python3 plugin/tests/run.py test_hooks test_piped_gate_hint`
## Non-goals
## Approach (options → choice → why)
Option 1: add one sentence to serve._prompt naming run.py and sampo task finish, and run _builder_check_deny before _gate_pipe_deny in the PreToolUse chain; likely outcome: most sessions never try the check, and a piped one is told once what to run instead. Option 2: use-what-exists: only reorder the hooks, leaving the prompt; likely outcome: still one refused turn per session, since the refusal is the only teaching. Option 3: do-less: only add the prompt sentence; fails if a session ignores it and pipes the check, then reads a pipe message that suggests the unpiped refused command and refuses again. Option 4: make the check exit 0 with a note in a lane; fails if a worker reads exit 0 as green and closes untested. Choice 1 (85%): cheapest, keeps the refusal honest, fixes both causes.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first: PromptNamesGateRule in test_serve.py and a piped wide check case in test_builder_wide_check.py  <- CURRENT
2. [ ] Add the sentence to serve._prompt, reorder _builder_check_deny ahead of _gate_pipe_deny in the hook chain, and add one line to plugin/agents/fm-builder.md
3. [ ] Run test_serve, test_builder_wide_check, test_hooks and test_piped_gate_hint green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k PromptNamesGateRule` → ✗ exit 1 · run.py: no test matches test_serve with -k PromptNamesGateRule [ran] [world c30dcdb9a4] (2026-12-03T15:41:59Z)
## Log
- 2026-12-03T15:38:25Z created
## Follow-ups captured
