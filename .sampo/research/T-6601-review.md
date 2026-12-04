Verdict: changes needed (T-5311 partly done; T-5312 first-name-only import gap).

## lens: intent
- MEDIUM site/forge.css:154,743,804 — .cue i rules and @keyframes cue remain; ForgeCssOrphans checked only .forge .cue{. Fixed: all three removed; test asserts no .cue selector or cue keyframes survive.
- LOW plugin/tests/test_serve.py ReadStateSilent mocks step_down, so the real chain is not exercised. Fixed: real step_down runs; only slowed and project_autonomy are set.

## lens: adversary
- Destructive sinks cleared (killsafe.killpg refuses non-plain pids; handoff unlink after pid match). No finding.
- LOW plugin/lib/sampo/wired.py:55-56 — _IMP_MOD and _IMP_NAME capture only the first name of an import list. Fixed: the whole list is read; test covers a multi-name import, a multi-line parenthesised import, and from sampo import core.

## lens: edge
- LOW plugin/lib/sampo/lanes.py:1836, 11383-11385 — literal /proc paths. Fixed: routed through PROC and _proc_ok(). live.py has further literal /proc reads: captured in T-5165 follow-ups (out of scope for T-4772).

## lens: design
- Only the orphaned .cue rules (now removed). Nothing else checked.

## Acceptance criteria
- T-3025, T-4762, T-4790, T-5310: pins on code already on base; tests run.
- T-4745: met by code path (step_down never calls announce) and now by the test.
- T-4772: met for the _busy_dirs and _held_paths walk; the two remaining literal sites fixed.
- T-5311: met after the fix.
- T-5312: met after the fix.
