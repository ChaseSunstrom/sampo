---
id: T-10479
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T18:25:18Z
updated: 2026-12-03T18:25:18Z
asked: derived
deferred_from: T-10300
---
# Review findings left on T-10300 after its fix rounds
## Raw request
> The lane pilot accepted T-10300 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/cli.py:988 The request was to make three red tests green, but the change also relaxes the builder guard: `sampo task audit <builder-id>` run from the main checkout now succeeds while the builder's lane directory still exists, so an audit is recorded on a builder's tas
> - intent: LOW plugin/lib/sampo/cli.py:987 The logged decision says the planned cwd-narrowing 'is not applied', but the code now contains exactly that narrowing (`from_main` on lines 986-987, added in the fix round), so the decision log no longer describes the code the user will get.
> - adversary: MEDIUM plugin/lib/sampo/cli.py:988 A builder working in its lane can run `cd <main checkout> && sampo task audit <its own id> self x ok`. From the main checkout, `from_main` is True (cwd_gr has a .git folder, cwd_proj is not None, in_lane is False), so `live` becomes False and the builder
> - adversary: LOW plugin/lib/sampo/cli.py:987 The fix-round findings are closed: from /tmp or any non-git cwd, cwd_gr is None so from_main is False and live stays True, keeping the builder refusal. The new check adds one git_root walk and one main_worktree git spawn per audit/done/finish/drop/auto call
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
- 2026-12-03T18:25:18Z created
## Follow-ups captured
