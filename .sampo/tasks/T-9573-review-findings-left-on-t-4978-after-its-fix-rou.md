---
id: T-9573
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/friction.py, plugin/tests/test_friction.py, CHANGELOG.md, docs/map]
depends_on: []
source: discovered
created: 2026-12-01T16:10:30Z
updated: 2026-12-01T16:10:30Z
asked: derived
deferred_from: T-4978
inferred_deps: [T-4978]
inferred_why: T-4978: named in its request
---
# Review findings left on T-4978 after its fix rounds
## Raw request
> The lane pilot accepted T-4978 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/friction.py:232 The earlier intent finding is not fixed: a `sampo task evidence --run` that exits 1 with only a bare 'Exit code 1' error (no '✗ exit 1' line) is still booked as a failed call, although the acceptance criterion says `sampo task evidence --run` that exit
> - intent: LOW plugin/lib/sampo/friction.py:225 Two answers the user did not ask for were added: a direct `cargo test` exit 101 (the base _a_no has no cargo branch, and the diff's removed lines show none), and `task prove --run` (base _SAMPO_ANSWERS covers only `task evidence`). Scenario: `cargo test -
> - intent: LOW plugin/lib/sampo/friction.py:229 Events logged before this change have no `crash` key, so `e.get("crash") is False` fails and a red python test run (exit 1) from an older event still counts as a failed call in the digest and in minutes() for the whole 7-day window. That is not what the u
> - maintainer: MEDIUM plugin/lib/sampo/friction.py:225 The `if prog == "cargo": return code == "101"` branch is new relative to f2316e74, so a direct `cargo test -q` failing with exit 101 now drops out of the digest and the minutes, though the request and AC2 name only the python runners and `sampo tas
> - maintainer: LOW plugin/lib/sampo/friction.py:179 `_SAMPO_WAIT` now accepts a path-prefixed verb (`plugin/bin/sampo task wait`, `./bin/fm task wait`), a behaviour change from the anchored old regex, and no test in test_a_wait_still_running_or_a_red_evidence_run_is_an_answer_not_friction covers it, wh
> - maintainer: LOW plugin/lib/sampo/friction.py:216 The `_a_no` docstring says `task evidence|prove --run` 'passes on its command's exit', but line 232 also requires the '✗ exit N' result line to equal the exit code, so a bare 'Exit code 1' from a sampo run is a failure, which the docstring does not sa
> - maintainer: LOW plugin/lib/sampo/friction.py:148 The cd/VAR-prefix stripping is now a fourth copy (`_LEAD`, alongside repeats.py:31, miss.py:28 `_CD`, fixes.py:52), and only `_LEAD` accepts a quoted DIR, so the copies disagree on `cd "/tmp/My Repo" && ...`.
> - maintainer: LOW plugin/lib/sampo/friction.py:203 `error_facts(err, cmd="")` gives `cmd` a default that no caller uses, since hooks.py:7869 always passes it, which is a speculative option.
> - maintainer: LOW plugin/lib/sampo/friction.py:445 The slow-hook marker ' slow hook (ms): ' is matched separately here and again in _slow_hooks at line 247, and the timing grammar lives in doctor.py:1777, so a change to one leaves the latency line and the slow-calls row disagreeing.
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
- 2026-12-01T16:10:30Z created
## Follow-ups captured
