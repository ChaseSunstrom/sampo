---
id: T-6177
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-23T04:33:22Z
updated: 2026-12-02T02:32:51Z
asked: derived
trigger: failure classes
trigger_key: 70ec55bf6563bafc
failure_class: stopped
inferred_deps: [T-5907]
inferred_why: T-5907: named in its request
batched_in: T-6722
---
# Repeated failure: stopped
## Raw request
> Repeated failure: stopped
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 14:21:12   hand close T-4381: T-4381 not finished; failing (recorded):; ac 3: python3 plugin/tests/run.py test_smith_adversary test_code test_code_close_scaffold → ✗ exit 124 · not run class: test_code_tui.Columns / run.py: stopped at its …
> - sampo: refused: T-5907: the local builder stopped (1); the brief's Log says why
> 
> Next: name the change that removes this class; its later instances are appended to this task.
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
- 2026-11-23T04:33:22Z created
- 2026-11-23T04:33:23Z instance: fm code: stopped: out of time (--deadline 1800 s) with the verify still failing after 0 fix rounds: criterion 1: `python3 plugin/tests/run.py test_lanes -k BriefRanges` failed: run.py: no test matches test_lanes with -k BriefRanges T-5965:…
- 2026-11-23T04:33:23Z instance: sampo: refused: T-5965: the local builder stopped (1); the brief's Log says why
- 2026-11-23T04:33:24Z instance: sampo: refused: T-6088: the local builder stopped (1); the brief's Log says why
- 2026-11-23T04:33:24Z instance: sampo: refused: T-6095: the local builder stopped (124); the brief's Log says why
- 2026-11-25T11:03:58Z instance: sampo: refused: T-6356: the local builder stopped (1); the brief's Log says why
- 2026-11-25T11:03:59Z instance: sampo: refused: T-6357: the local builder stopped (1); the brief's Log says why
- 2026-11-25T11:03:59Z instance: fm code: stopped: out of time (--deadline 2400 s) with the verify still failing after 0 fix rounds: criterion 1: `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` failed: sampo: can't open ~/.claude/foreman/state/projects…
- 2026-11-25T11:04:00Z instance: fm code: stopped: out of time (--deadline 2400 s) with the verify still failing after 2 fix rounds: criterion 1: `python3 plugin/tests/run.py test_train -k OverlapSplitKeepsOthers` failed: sampo: can't open ~/.claude/foreman/state/projects…
- 2026-11-25T11:04:00Z instance: sampo: refused: T-6360: the local builder stopped (75); the brief's Log says why
- 2026-11-26T01:50:43Z batched into T-6722
- 2026-11-27T16:12:04Z instance: 10:03:54 sampo lane land: stopped: fast-forward of main to 9d6ebba68 refused: error: Unable to create '/tmp/fmtest-3841899-mwtsifa0/tmp98xa8_k8/app/.git/index.lock': File exists.
- 2026-11-28T06:59:07Z instance: 00:32:52 Stopped: fast-forward of main to ce0e88c39 refused: error: Unable to create '/tmp/fmtest-4138953-33bsyg4k/tmp4mqm46m2/app/.git/index.lock': File exists.
- 2026-11-28T06:59:07Z instance: 00:32:52 sampo lane land: stopped: fast-forward of main to ce0e88c39 refused: error: Unable to create '/tmp/fmtest-4138953-33bsyg4k/tmp4mqm46m2/app/.git/index.lock': File exists.
- 2026-11-28T12:43:45Z instance: 06:13:48 {"task": "T-0001", "next": "fm task show T-0001", "event": "error", "text": "fm code: stopped: out of time (--deadline 6 s) before step:1 was done; fm code --resume T-0001 carries on", "ts": 1795864957.2}
- 2026-11-29T04:59:04Z instance: 22:57:46 Stopped: fast-forward of main to 48f27669e refused: error: Unable to create '/tmp/fmtest-1993832-0psvq418/tmp1ck15vdr/app/.git/index.lock': File exists.
- 2026-11-29T04:59:04Z instance: 22:57:46 sampo lane land: stopped: fast-forward of main to 48f27669e refused: error: Unable to create '/tmp/fmtest-1993832-0psvq418/tmp1ck15vdr/app/.git/index.lock': File exists.
- 2026-11-29T10:53:59Z instance: 04:35:03 {"task": "T-0001", "next": "fm task show T-0001", "event": "error", "text": "fm code: stopped: out of time (--deadline 6 s) before step:1 was done; fm code --resume T-0001 carries on", "ts": 1795944389.7}
- 2026-12-02T02:32:51Z instance: 19:12:23 {"task": "T-0001", "next": "fm task show T-0001", "event": "error", "text": "fm code: stopped: out of time (--deadline 6 s) before step:1 was done; fm code --resume T-0001 carries on", "ts": 1796172314.3}
## Follow-ups captured
