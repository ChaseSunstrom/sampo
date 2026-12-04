---
id: T-5631
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-26T01:51:32Z
batched_in: T-6814
---
# A "wrap" card is a manifest (argv template plus one parser from a fixed list, no gen.py)…
## Raw request
> FEATURE: A "wrap" card is a manifest (argv template plus one parser from a fixed list, no gen.py) that returns typed facts from a jailed tool run
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: callcards.py:178 knows py, template, model and chain only; `sampo quiet` (cli.py:5364) and `sampo check` give a pass line or a raw tail with no typed facts, and `sampo fail` handles test failures only (canary cmd_quiet found); the jail (callcards.py:626 _system_reads) reads /usr, /lib, /bin and the scratch copy, which has no .git, so first manifests must be file tools: jq and rg (both in /usr/bin). Lead effect: a typed {matches:[file:line]} or {errors:[...]} replaces a 100-line tool log and its re-read.
> DONE-WHEN: `sampo card list` shows wrap cards `rg-matches` and `jq-paths`, each with 3 tests.json cases (facts, bad_input, tool missing -> environment) that pass :: python3 plugin/tests/run.py test_callcards -k wrap
> DONE-WHEN: a wrap card runs under the same landlock and seccomp as a py card and a manifest naming a shell or a path outside the allowed dirs is refused at load :: python3 plugin/tests/run.py test_callcards -k wrap_confined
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
- 2026-11-22T06:07:16Z created
- 2026-11-26T01:51:32Z batched into T-6814
## Follow-ups captured
