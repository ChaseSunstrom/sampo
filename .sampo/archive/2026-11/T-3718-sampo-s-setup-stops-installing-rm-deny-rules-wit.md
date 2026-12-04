---
id: T-3718
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T20:17:03Z
updated: 2026-11-07T20:22:26Z
---
# Sampo's setup stops installing rm deny rules: with Bash(rm -rf /*) and friends in settings, Claude Code denies every rm -rf of an absolute path and, for a command it can't parse simply, finds the rule's text in it and asks 'dangerous rm command not ruled out' even in bypass mode; Ward and Claude Code's own bypass-immune removal check already stop catastrophic deletes. An existing install drops the rm rules Sampo added (never the user's own), and doctor stops expecting them
## Raw request
> Sampo's setup stops installing rm deny rules: with Bash(rm -rf /*) and friends in settings, Claude Code denies every rm -rf of an absolute path and, for a command it can't parse simply, finds the rule's text in it and asks 'dangerous rm command not ruled out' even in bypass mode; Ward and Claude Code's own bypass-immune removal check already stop catastrophic deletes. An existing install drops the rm rules Sampo added (never the user's own), and doctor stops expecting them
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] install-user writes no rm deny rule; an existing manifest whose deny_added holds them loses exactly those (a user's own deny rule, rm or not, stays); doctor's deny check passes after — verify with `python3 plugin/tests/run.py test_setup test_doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests: test_setup (fresh install has no rm rule; a re-run over an old install removes Sampo's rm rules, keeps the user's own) and test_doctor  <- CURRENT
2. [ ] setup.DENY_RULES without the rm rules; install-user prunes deny_added entries no longer in DENY_RULES from settings and the manifest
3. [ ] run it on this machine (setup re-run), then confirm with a headless claude probe that rm -rf /tmp/x runs in bypass mode
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T20:17:03Z created
- 2026-11-07T20:22:26Z dropped: folded into T-3704: the same lane drops Sampo's rm deny rules and prunes them from installs
## Follow-ups captured
