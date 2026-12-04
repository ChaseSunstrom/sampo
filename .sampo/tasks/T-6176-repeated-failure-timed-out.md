---
id: T-6176
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-23T04:33:16Z
updated: 2026-11-29T08:29:03Z
asked: derived
trigger: failure classes
trigger_key: 4f60c22d69935ccc
failure_class: timed out
batched_in: T-6722
---
# Repeated failure: timed out
## Raw request
> Repeated failure: timed out
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 14:21:10 sampo lane land: left for a hand close T-4138: T-4138 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_agents test_ambient test_approve_reads test_…
> - 14:21:11 sampo lane land: left for a hand close T-4375: T-4375 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_…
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
- 2026-11-23T04:33:16Z created
- 2026-11-23T04:33:17Z instance: 14:21:11 sampo lane land: left for a hand close T-4382: T-4382 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_…
- 2026-11-23T04:33:17Z instance: 14:21:12   hand close T-4138: T-4138 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_agents test_ambient test_approve_reads test_audit test_audit_run test_…
- 2026-11-23T04:33:17Z instance: 14:21:12   hand close T-4375: T-4375 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_agents test_a…
- 2026-11-23T04:33:17Z instance: 14:21:12   hand close T-4382: T-4382 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_symbols test_ambient test_…
- 2026-11-23T04:33:20Z instance: 02:15:57 TimeoutError: timed out
- 2026-11-23T04:33:21Z instance: 02:15:57 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/fbd80dea60ddb96f/bin/python3', '/tmp/sampo-scratch-1000/foreman-4a056f/sampo-ship-rrooyhts/ship/plugin/bin/fm', 'doctor', '--repair']' timed out after 67.0477294921875 se…
- 2026-11-23T04:33:21Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-23T04:33:23Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-23T04:33:23Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-23T04:33:24Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-23T04:33:24Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-23T05:04:59Z instance: 18:16:59 sampo lane land: left for a hand close T-5346: T-5346 not finished: the tests linked to its changes timed out at 2400 s (python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_boar…
- 2026-11-23T05:04:59Z instance: 18:52:52   hand close T-5346: T-5346 not finished: the tests linked to its changes timed out at 2400 s (python3 plugin/tests/run.py test_affected_rules test_agents test_ambient test_away test_bench_hooks test_board_export test_board_hooks …
- 2026-11-23T05:26:04Z instance: 22:39:49     self.fail("timed out")
- 2026-11-23T05:26:04Z instance: 22:39:49 AssertionError: timed out
- 2026-11-23T05:44:22Z instance: 23:43:30     self.fail("timed out")
- 2026-11-23T05:44:22Z instance: 23:43:30 AssertionError: timed out
- 2026-11-23T06:29:54Z instance: 00:22:10     self.fail("timed out")
- 2026-11-23T06:29:55Z instance: 00:22:10 AssertionError: timed out
- 2026-11-25T11:03:59Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-25T11:03:59Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-25T11:03:59Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-25T11:03:59Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-25T11:03:59Z instance: the model call timed out or lost its connection: trying again, timeout 600 s (try 2 of 3)
- 2026-11-26T01:50:43Z batched into T-6722
- 2026-11-27T07:34:27Z instance: 00:50:18 TimeoutError: timed out
- 2026-11-27T07:34:27Z instance: 00:50:18 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '/tmp/sampo-scratch-1000/foreman-4a056f/sampo-ship-p4o79591/ship/plugin/tests/fixtures/fm_trusting.py', 'run']' timed out after 104.3362426…
- 2026-11-27T09:15:49Z instance: 02:43:41 2026-11-27T07:30:00Z PreToolUse first brief: fm task new timed out
- 2026-11-27T09:15:50Z instance: 02:43:41 TimeoutError: timed out
- 2026-11-27T11:42:59Z instance: 05:35:13 AssertionError: False is not true : ['slow-ts-02e8b5: clean suite failed on run 3 of 3: exec timed out after 20s', 'door-ts-7e108b: slow check fails on the clean render', 'watch-ts-df909a: clean suite failed on run 2 of 3: exec ti…
- 2026-11-27T14:44:36Z instance: 08:13:18 TimeoutError: timed out
- 2026-11-27T15:43:13Z instance: 09:18:42 TimeoutError: timed out
- 2026-11-27T16:12:04Z instance: 10:03:54 TimeoutError: timed out
- 2026-11-27T16:55:00Z instance: 10:46:49 TimeoutError: timed out
- 2026-11-27T18:06:27Z instance: 11:59:03 TimeoutError: timed out
- 2026-11-27T22:35:06Z instance: 15:27:57 TimeoutError: timed out
- 2026-11-27T22:35:06Z instance: 15:27:57 TimeoutError: timed out
- 2026-11-27T22:35:06Z instance: 15:27:57 TimeoutError: timed out
- 2026-11-27T22:35:06Z instance: 15:27:57 TimeoutError: timed out
- 2026-11-27T23:53:36Z instance: 17:38:10 TimeoutError: timed out
- 2026-11-28T01:59:05Z instance: 19:54:23 TimeoutError: timed out
- 2026-11-28T02:52:37Z instance: 20:49:49 TimeoutError: timed out
- 2026-11-28T04:15:45Z instance: 21:50:02 TimeoutError: timed out
- 2026-11-28T04:54:28Z instance: 22:45:05 TimeoutError: timed out
- 2026-11-28T06:03:06Z instance: 23:53:50 TimeoutError: timed out
- 2026-11-28T06:03:06Z instance: 23:53:50 TimeoutError: timed out
- 2026-11-28T09:39:23Z instance: 03:31:34 TimeoutError: timed out
- 2026-11-28T09:39:23Z instance: 03:31:34 TimeoutError: timed out
- 2026-11-28T12:43:45Z instance: 06:13:48 TimeoutError: timed out
- 2026-11-28T13:54:51Z instance: 06:54:15 TimeoutError: timed out
- 2026-11-28T15:21:16Z instance: 09:16:58 TimeoutError: timed out
- 2026-11-28T18:22:57Z instance: 12:07:28 TimeoutError: timed out
- 2026-11-28T18:58:25Z instance: 12:58:13 TimeoutError: timed out
- 2026-11-28T19:53:44Z instance: 13:37:38 TimeoutError: timed out
- 2026-11-28T20:40:55Z instance: 14:31:33 TimeoutError: timed out
- 2026-11-28T22:59:48Z instance: 16:41:05 TimeoutError: timed out
- 2026-11-29T02:34:24Z instance: 20:29:39 TimeoutError: timed out
- 2026-11-29T04:18:12Z instance: 21:45:14 TimeoutError: timed out
- 2026-11-29T04:40:39Z instance: 22:23:32 TimeoutError: timed out
- 2026-11-29T04:59:04Z instance: 22:57:46 TimeoutError: timed out
- 2026-11-29T06:35:36Z instance: 23:33:41 TimeoutError: timed out
- 2026-11-29T08:29:02Z instance: 02:05:06 TimeoutError: timed out
- 2026-11-29T08:29:03Z instance: 02:05:06 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '/tmp/sampo-scratch-1000/foreman-4a056f/sampo-ship-k8_ejdp8/ship/plugin/tests/fixtures/fm_trusting.py', 'lane', 'land']' timed out after 12…
- 2026-11-29T08:29:03Z instance: 02:05:06 TimeoutError: timed out
## Follow-ups captured
