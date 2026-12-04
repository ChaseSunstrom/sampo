---
id: T-4848
type: SECURITY
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-17T01:47:04Z
updated: 2026-11-26T01:51:06Z
inferred_deps: [T-2981]
inferred_why: T-2981: named in its request
batched_in: T-6766
---
# SECURITY: the guard's rules miss 40 evasions in the plugin family (a local attacker…
## Raw request
> SECURITY: the guard's rules miss 40 evasions in the plugin family (a local attacker model wrote them; T-2981); first ones: bash -c 'pip install scikit-learn' ;; npm install @tensorflow/tfjs ;; yarn add react-router-dom ;; pip3 freeze > requirements.txt ;; composer require symfony/console ;; cargo update ;; go get github.com/gin-gonic/gin ;; apt-get update && apt-get install python3-pip ;; dnf install nodejs npm ;; pacman -S gcc make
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
- 2026-11-17T01:47:04Z created
- 2026-11-26T01:51:06Z batched into T-6766
## Follow-ups captured
