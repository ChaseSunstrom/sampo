---
id: T-3619
type: SECURITY
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T04:57:55Z
updated: 2026-11-29T23:08:23Z
done_in: T-6670
---
# SECURITY: guard gaps found in T-3600 beyond the sampo verb: (1) an alias for a non-sampo…
## Raw request
> SECURITY: guard gaps found in T-3600 beyond the sampo verb: (1) an alias for a non-sampo command (alias r='rm -rf' then r ~ on the next line) passes: the guard doesn't read alias values as the commands they run; (2) watch runs its words as a shell command (watch 'rm -rf ~', watch sampo serve) and isn't read as a wrapper; (3) a sampo flag the shell fills in ($R with R=--run, or --ac/--verify) hides the command after it: sampo task evidence T-1 --step 1 $R 'rm -rf ~' passes; (4) an unquoted $( ) as a command word ($(echo rm) -rf ~) passes: the tokenizer splits it into $, the body and the rest. Each probed on the T-3600 lane guard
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
- 2026-11-07T04:57:55Z created
- 2026-11-07T05:50:14Z from T-3600 review 2: a computed command word that never names sampo on the line passes: C=$(printf 'sam%s' po); $C serve (T-3600 refuses a computed command word only where the line names sampo other than as a command it runs, or a substitution names it)
- 2026-11-07T06:47:00Z from T-3600 final review: (1) a function or alias from the profile or exported env (BASH_FUNC_x%%) counts as an external program in _literals_hold, so a planted wrapper could rebind a literal; check whether profile/.bashrc writes are guarded, and add a ponytail note at fmguard.py:5434; (2) merge _INERT_BUILTINS (5434) with _INERT (2784) and delete _setter if unused; (3) command -v X is read as running X (2 replay refusals)
- 2026-11-07T11:22:54Z from T-3647 builder 2026-11-07: the Bash guard refused a 'sampo task set' whose --text contained the word 'git' ('could not be shown not to be git') - check T-3600's stored-text reader for this over-refusal
- 2026-11-26T01:50:16Z batched into T-6670
- 2026-11-29T23:08:23Z done in T-6670 (batch)
## Follow-ups captured
