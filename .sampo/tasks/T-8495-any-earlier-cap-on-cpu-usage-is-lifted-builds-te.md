---
id: T-8495
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-30T01:50:26Z
updated: 2026-12-04T01:05:31Z
asked: derived
steer_method_rate: 0.218
builder: 2026-12-04T01:05:31Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
---
# Any earlier cap on CPU usage is lifted: builds, tests, benchmarks, compiles and other…
## Raw request
> you can go back to 100% CPU if you want
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1 (chosen): the user's 2026-11-30 steer 'you can go back to 100% CPU if you want' lifts the game cap (sampo cpu when, T-8475: 40% while Rocket League runs) and means Sampo and the builders may use every core until the user asks otherwise. Today the live state already shows it (no rules, cpu.max max, no app cap applied), but nothing proves it stays true and the steer was never recorded as a standing rule with a check, which is what the exam asks (decide --cites 'user steer' --check CMD, then build that check). So: build one command that fails when any CPU cap is still in force and names how to lift it, and record the rule with that command as its check. Reading 2 (ruled out): strip every nice wrapper, the session's idle CPU priority (T-4988) and the test slot count; those are not a cap on the CPU Sampo may use (idle priority still lets Sampo take every cycle the user's programs leave, and the slots equal the core count), the expander's 'remove nice and cpulimit wrappers' line overreads a one-line steer, and the desktop-first rule (user 2026-11-09) stays. Limits on memory, disk and network stay as they were.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo cpu lifted exits 1 and names each cap in force (a nonmax cpu.max on the session scope or a Sampo unit, an applied app cap, a live recorded sampo cpu cap) with the command that lifts it, and exits 0 with no caps and idle priority only as a note, on the fake cgroup tree — verify with `python3 plugin/tests/run.py test_cpu`
- [ ] sampo cpu lifted is listed in the cpu parser choices and its help, the CHANGELOG, and the cpu docs, and the docs and CLI-help tests stay green — verify with `python3 plugin/tests/run.py test_docs`
- [ ] the steer is recorded as a standing decision citing the user steer with its check, and its check runs green on this machine — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: no CPU cap' | grep -qx '[1-9][0-9]*'`
## Non-goals
## Approach (options → choice → why)
Option 1: add `sampo cpu lifted` to cpu.py (read-only, exit 0 when nothing limits the session): it reads cpu.max of the session scope and of every Sampo or Claude systemd user unit (reusing app_scan's unit discovery), the app rules' applied caps and override, and the recorded sampo cpu cap if its scope still exists; it prints each cap found with the command that lifts it (sampo cpu cap off, sampo cpu when off) and exits 1; the idle priority is shown as a note, never a failure; then record the steer with sampo decide --cites 'user steer' --check 'sampo cpu lifted'. likely outcome: the standing rule is verifiable in one call and a forgotten cap (a stale 25% cap record, a game rule left applied) is caught the next time anyone runs the check. Option 2: use-what-exists: only record the decision with --check 'sampo cpu show --json' and read limit_cores by eye; likely outcome: the check cannot fail by exit code, so it proves nothing and the steer stays unenforced. Option 3: do-less: close as already done because the live state is unlimited; fails if a cap returns (a game rule, a hand cpu cap) and nobody notices, which is the miss the exam names. Option 4: remove the nice wrappers, the idle priority and raise the slots; fails because it overreads one line of steer, undoes the desktop-first rule the user set on 2026-11-09 and T-4988, and CPU pegging was the user's own complaint on 2026-11-06. Choice 1 (75%): it reuses the existing cap, idle and when code and the app_scan unit finder, adds one small read-only verb, is testable with the fake cgroup tree test_cpu.py already builds, and gives the decision a check that can go red.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing test class Lifted in plugin/tests/test_cpu.py on the existing fake cgroup tree (App/Base helpers): no caps gives exit 0, a cpu.max of 400000 100000 on the session scope gives exit 1 naming it and 'sampo cpu cap off', an applied app cap gives exit 1 naming 'sampo cpu when off', a recorded cap whose scope is gone is ignored, idle priority alone stays exit 0  <- CURRENT
2. [ ] Add lifted() to plugin/lib/sampo/cpu.py (read-only: cpu.max of the session scope and of the units app_scan finds, the app state's applied map and override, the recorded cap when its scope exists) and wire the 'lifted' action in cmd_cpu and the choices and help in plugin/lib/sampo/cli.py; add a CHANGELOG line and a sentence in the cpu module docstring
3. [ ] Run test_cpu and test_docs in the foreground, then record the standing rule with sampo decide --cites 'user steer' --check 'sampo cpu lifted' --why 'Standing: no CPU cap unless asked (user 2026-11-30: Sampo may use 100% of the CPU again; only the CPU cap is lifted, desktop-first idle priority and non-CPU limits stay)' and run sampo cpu lifted for the evidence
## Resume here
## Docs impact
## Verification evidence
- (ac 3) `sampo decide --list -n 100000 | grep -ci 'Standing: no CPU cap' | grep -qx '[1-9][0-9]*'` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.cache/sampo-scratch-1000/foreman-4a056f/sampo-brief-iv854dih/wt [ran] [world c30dcdb9a4] (2026-12-03T19:17:34Z)
- (ac 3) `sampo decide --list -n 100000 | grep -ci 'Standing: no CPU cap' | grep -qx '[1-9][0-9]*'` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.cache/sampo-scratch-1000/foreman-4a056f/sampo-brief-1nurcve9/wt [ran] [world c30dcdb9a4] (2026-12-04T01:05:17Z)
## Log
- 2026-11-30T01:50:26Z created
- 2026-12-04T01:05:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8495.builder.md
## Follow-ups captured
