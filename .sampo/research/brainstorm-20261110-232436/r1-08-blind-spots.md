# Brainstorm — lens: blind spots

- **Re-test every blocker and auto-unblock** — FEATURE — value 5 — effort M — risk low — category: autonomy
  Why: T-4171 and "stale blocks are re-checked hourly" are blind to the class: a task parked on a condition (task done, slot open, GPU free) is never re-tested, so the queue stalls until a human pokes it. Brainstorm should have asked: "when a blocker is a condition, who re-evaluates it on a schedule?" Done when: `sampo status` shows zero tasks blocked > 1 h without a re-test timestamp, and unblocking is logged.
- **Make Sampo think before it reports 'fixed'** — FEATURE — value 5 — effort M — risk low — category: verification
  Why: 54 steers root in "fixed" reported without checking the real thing (T-4169). The question missed: "what is the agent's evidence path from 'done' to 'actually done' before it claims it?" This is the user's core unspoken need. Done when: a `sampo verify --goal` step forces the agent to re-run the acceptance criterion against the live state and show the output in the task record.
- **Stop the Stop hook while its own gate is still running** — FIX — value 4 — effort S — risk low — category: noise
  Why: T-4163: 103 nags on JARVIS box. Question: "does the nag system know which of its own checks are in-flight and stay silent?" Else in class: every periodic reminder that fires during the process it reminds about. Done when: log shows zero Stop-hook nags during an active evidence run for the same task.
- **Count guard parse-failures separately from real risk** — FIX — value 4 — effort S — risk med — category: risk budget
  Why: T-4162: 98 of 146 blocks were parse gaps, stepping autonomy down falsely. Question: "when a guard can't parse, does the budget treat 'unknown' as 'danger'?" Else in class: any metric that conflates missing data with negative data. Done when: `sampo risk` shows parse-failures in a separate bucket that doesn't lower the autonomy tier.
- **Auto-lift `sampo pause --until` without user action** — FIX — value 4 — effort S — risk low — category: autonomy
  Why: T-4165: 10.5 h idle because only the user could lift the pause. Question: "does a time-based constraint have a self-expiring mechanism, or does it assume a human will notice the clock?" Done when: `sampo status` after the pause time shows the session resumed with a log line "pause auto-lifted at <time>."
- **Teach Sampo from each day's user messages** — FEATURE — value 5 — effort L — risk med — category: learning
  Why: T-4169 and "steers teach Sampo": 70% of user messages repeat something already said. Question: "after a steer, does the agent update its own context so the next session starts with that knowledge?" This is the "I shouldn't need to say this again" need. Done when: a steer about X in session 1 means session 2's first relevant decision already applies X, measurable by steer-repeat rate dropping.
- **Mine JARVIS logs for what Sampo got wrong** — RESEARCH — value 5 — effort M — risk low — category: feedback
  Why: The user explicitly asked to mine 1.2 GB of transcripts. Question: "are other machines' Sampo runs fed back into this one's improvement loop?" Else in class: no cross-machine learning of failures. Done when: a report lists 20+ ranked findings from JARVIS logs, each tied to a specific Sampo behavior or setting.
- **Oversee child sessions and file upstream fixes** — FEATURE — value 4 — effort M — risk med — category: fleet
  Why: T-4171: "child sessions overseen." Question: "does the parent Sampo read the child's commits and self-inbox to catch fixes the child made but the parent missed?" Done when: a JARVIS box Sampo commit produces an auto-filed task in the parent's queue with a diff summary.
- **Local models do real queue work, measured** — FEATURE — value 5 — effort L — risk med — category: cost
  Why: T-4168: user wants local models measured against Claude for S/M tasks. Question: "is there a lane path for local models on real tasks, with a scorecard?" This is the cost/efficiency core. Done when: `sampo exam --local` runs a task on a local model, records tokens/time/pass, and the scorecard shows local vs frontier delta.
- **Track promises across turns** — FEATURE — value 4 — effort M — risk low — category: continuity
  Why: T-4169: "promises tracked: each reply's 'Next:' is recorded." Question: "when the agent says 'I'll do X next,' does the next turn check if X was started?" Done when: a session log shows a "you said X next" warning when the next turn doesn't start X.
- **Background work runs on need, not the clock** — FEATURE — value 5 — effort M — risk low — category: scheduling
  Why: User: "never on the clock." Question: "does each background job have an event trigger (message, task close, land) instead of a cron?" Done when: no background job runs at a fixed interval; all are event-driven, logged with their trigger.
- **Machine-wide load gates new lanes** — FEATURE — value 4 — effort M — risk low — category: resource
  Why: "machine-wide load acts." Question: "does Sampo read the host's load and back off, or only its own cgroup?" Done when: when host load > bar, new lanes wait and running ones get `nice 19`, logged.
- **Re-ask: is it a miss or a status poll?** — FEATURE — value 4 — effort M — risk med — category: intent
  Why: User asked: "does a re-ask mean 'this missed' or 'I'm checking progress'?" Question: "does the agent classify the user's repeated message as a failure signal or a check-in?" Done when: steer mining labels each repeated message as `miss` or `poll`, and `miss` triggers the verify step.
- **The idle gap: Sampo waits for 'continue'** — FEATURE — value 5 — effort M — risk low — category: autonomy
  Why: User: "idle until told 'continue'" is a root cause. Question: "when the queue is non-empty and a lane is free, does Sampo start without a prompt?" Done when: a session with 3 ready tasks and 1 free lane starts a task within 60 s without a user message.
- **One instruction generalizes to its class** — FEATURE — value 5 — effort L — risk med — category: learning
  Why: User: "generalise one instruction to its class." Question: "when the user corrects X in case A, does Sampo update its rule for all cases in class A, not just the current task?" Done when: a steer about file naming in one task causes the next task in the same class to apply the naming rule without a second steer.

Next question: Which of the 13 existing standing rules are actually enforced by a code path, and which are only in memory? For each unenforced rule, what is the cheapest check that would make it load-bearing?
Next question: When the user says "I shouldn't even need to send this message," what is the exact set of agent behaviors (verify-before-report, remember-steer, generalize, self-resume) that would make that specific message unnecessary, and which of those have zero code today?
