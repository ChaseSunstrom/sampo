---
id: T-9303
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/lib/sampo/smith.py, plugin/tests/test_close_gates.py, plugin/tests/test_land_merged.py, plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/split.py]
depends_on: []
source: discovered
created: 2026-12-01T07:27:06Z
updated: 2026-12-01T07:27:06Z
asked: derived
deferred_from: T-6658
inferred_deps: [T-6658]
inferred_why: T-6658: named in its request
---
# Review findings left on T-6658 after its fix rounds
## Raw request
> The lane pilot accepted T-6658 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - adversary: MEDIUM plugin/lib/sampo/train.py:6721 The fix delta does not address the earlier adversary finding: _settle_proof still runs every acceptance criterion's verify command at land, and the delta widens the trigger from FIX to any type (line 6717 now calls proof_gap(force=True)), so a builder
> - adversary: LOW plugin/lib/sampo/train.py:6729 subprocess.run with timeout=left kills only the sampo prove process, while the criterion's bash runs in its own session (core.py:3376-3377), so when the outer timeout fires during a green run (run_s=floor(left/2) plus git worktree overhead always exceeds
> - adversary: LOW plugin/lib/sampo/split.py:129 tick_named_steps ticks any open step of any task whose text names the child, using as proof every passing run of the child regardless of what the run checked, so an unrelated trivial run such as `true` marks the parent's step done with its evidence.
> - intent: MEDIUM plugin/lib/sampo/split.py:149 When a child's close ticks the last open step of a parent, tick_named_steps only appends a Log line and prints 'every step is done: sampo task finish <parent>' (lines 147-152); it never closes the parent, so a parent like T-2886 stays planned until someon
> - intent: LOW CHANGELOG.md:13 The changelog entry says 'a land closes a merged fix by running its own criterion', but the fix round removed the FIX-only gate in _settle_proof (train.py:6717 now calls proof_gap(force=True)), so the behaviour now covers any merged task; the user would read the release n
> - intent: LOW plugin/lib/sampo/train.py:6700 _settle_proof runs every criterion command through prove (up to PROVE_S seconds) whenever the only gap is a missing red→green proof, even when the task also has other close gaps that will still force a hand close; the request asked for the proof to be run o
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
- 2026-12-01T07:27:06Z created
## Follow-ups captured
