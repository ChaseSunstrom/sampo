---
id: T-5206
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/bench.py, plugin/tests/test_yardrun.py]
depends_on: [T-5205, T-5006, T-5009, T-5118]
source: user
created: 2026-11-19T06:11:58Z
updated: 2026-11-26T01:51:16Z
parent: T-4314
big_key: c3
big_sig: 5ae9cb17
harness_plan: big
batched_in: T-6784
---
# sampo bench yardstick pin and run on the command line
## Raw request
> Child c3 of T-4314 (The yardstick): sampo bench yardstick pin and run on the command line
## Interpretation
T-4314's Design, the interfaces this child touches:
- decision: waves: c1 and c4 share no file and run first; c2 after c1, c3 after c2, c5 after c3 and c4; docs/map/files-lib-4.md is c1 then c2; plugin/tests/test_yardrun.py is c2 then c3
- note: risk: T-3364 and T-3365 lanes change bench.py (about 140 and 170 lines, not a rewrite); c3 touches only the yardstick dispatch, so a conflict is small
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo bench yardstick pin and sampo bench yardstick run --arm local or --arm claude reach yardrun with their flags and print the set and the run record (or --json); a bad --arm is a usage error; run is refused while Sampo is paused; plain sampo bench yardstick still prints the table — verify with `python3 plugin/tests/run.py test_yardrun`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] add a CLI class to test_yardrun that calls the bench verb in process with yardrun patched, then the pin and run sub-verbs under the yardstick parser in cli.py and their dispatch in bench.cmd_bench  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:58Z created
- 2026-11-19T06:19:15Z set depends_on=['T-5205', 'T-5006', 'T-5009', 'T-5118']
- 2026-11-26T01:51:16Z batched into T-6784
## Follow-ups captured
