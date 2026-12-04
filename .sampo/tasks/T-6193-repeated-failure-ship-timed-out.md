---
id: T-6193
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-23T05:26:04Z
updated: 2026-11-27T09:15:50Z
asked: derived
trigger: failure classes
trigger_key: 750a7cd4981c1572
failure_class: ship timed out
batched_in: T-6722
---
# Repeated failure: ship timed out
## Raw request
> Repeated failure: ship timed out
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 22:39:49 subprocess.TimeoutExpired: Command '['sh', '-c', 'sleep 60; true', '20261028-090000-abcd']' timed out after 10 seconds
> - 22:39:49 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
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
- 2026-11-23T05:26:04Z created
- 2026-11-23T05:26:05Z instance: 22:39:49 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T05:26:05Z instance: 22:39:49 subprocess.TimeoutExpired: Command '['sh', '-c', 'sleep 60; true', '20261028-090000-bbbb']' timed out after 20 seconds
- 2026-11-23T05:44:22Z instance: 23:43:30 subprocess.TimeoutExpired: Command '['sh', '-c', 'sleep 60; true', '20261028-090000-bbbb']' timed out after 20 seconds
- 2026-11-23T05:44:22Z instance: 23:43:30 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T05:44:22Z instance: 23:43:30 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T05:44:23Z instance: 23:43:30 subprocess.TimeoutExpired: Command '['sh', '-c', 'sleep 60; true', '20261028-090000-abcd']' timed out after 10 seconds
- 2026-11-23T06:29:54Z instance: 00:22:10 subprocess.TimeoutExpired: Command '['sh', '-c', 'sleep 60; true', '20261028-090000-bbbb']' timed out after 20 seconds
- 2026-11-23T06:29:54Z instance: 00:22:10 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T06:29:54Z instance: 00:22:10 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T06:29:55Z instance: 00:22:10 subprocess.TimeoutExpired: Command '['sh', '-c', 'sleep 60; true', '20261028-090000-abcd']' timed out after 10 seconds
- 2026-11-23T07:29:16Z instance: 01:03:51 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T07:29:16Z instance: 01:03:51 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T08:30:17Z instance: 01:42:08 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T08:30:17Z instance: 01:42:08 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T08:30:18Z instance: 02:10:12 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-23T08:30:18Z instance: 02:10:12 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T01:39:21Z instance: 19:33:01 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T01:39:22Z instance: 19:33:01 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T01:50:43Z batched into T-6722
- 2026-11-26T02:57:59Z instance: 20:33:19 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T02:57:59Z instance: 20:33:19 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T03:52:35Z instance: 21:29:15 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T03:52:35Z instance: 21:29:15 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T08:31:04Z instance: 22:16:39 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-26T08:31:04Z instance: 22:16:39 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
- 2026-11-27T09:15:50Z instance: 02:43:41 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '/tmp/sampo-scratch-1000/foreman-4a056f/sampo-ship-u05zhf32/ship/plugin/hooks/hook', 'UserPromptSubmit']' timed out after 16.875 seconds
## Follow-ups captured
