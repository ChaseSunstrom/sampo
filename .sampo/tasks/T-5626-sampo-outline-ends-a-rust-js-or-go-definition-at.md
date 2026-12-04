---
id: T-5626
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-29T18:10:56Z
done_in: T-6689
---
# `sampo outline` ends a Rust, JS or Go definition at its closing brace, not at the next…
## Raw request
> FIX: `sampo outline` ends a Rust, JS or Go definition at its closing brace, not at the next definition's doc comment
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: map.py:896-906 ends each non-Python definition at the next same-or-shallower definition minus blank lines, so `sampo outline plugin/native/crates/sampo-fast/src/main.rs` prints 57-77 for fn main, which closes on line 75, while `sampo sym` is exact via instr.py:33 _brace_end (canary outline, _brace_end, cmd_sym found); tree_sitter is not installed (find.py:1017), so the fix uses brace matching. Lead effect: the offset/limit range outline tells the lead to Read is exact, with no over-read and no second range read.
> DONE-WHEN: `sampo outline plugin/native/crates/sampo-fast/src/main.rs` prints fn main as 57-75 :: sampo outline plugin/native/crates/sampo-fast/src/main.rs | grep -c "57-75 .*fn main"
> DONE-WHEN: outline and sym give the same range for every definition of three fixtures (rs, js, go) :: python3 plugin/tests/run.py test_outline_grep -k brace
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
- 2026-11-26T01:50:27Z batched into T-6689
- 2026-11-29T18:10:56Z done in T-6689 (batch)
## Follow-ups captured
