# T-3811 profile: one snapshot() and one machine() build

Measured with plugin/tests/live_profile.py on foreman-4a056f (2,724 brief files in tasks/), niced, process CPU.
Could not write to state/projects/foreman-4a056f/research/ (Sampo's state goes only through fm), so it lives here.

## Before (the interrupted run's WIP and the base's behaviour)
- Live server with one idle visible tab: 0.19 cores (the brief's 94 ticks in 5 s), 412 MB RSS.
- Every keyed collector called effective_autonomy (meta.json loads: about 150 per call, 14 calls per build), and a
  stat of all 2,724 briefs ran in each of those calls: snapshot cold 3,516 ms, nothing-changed build 485 ms.
- gpu forked nvidia-smi on every build; stats re-read the 570k-line moon store every 30 s (spend.jsonl was in its sig).

## After (this change)
- snapshot, nothing changed: warm 37 ms (one brief sig pass 10 ms, jobs 12 ms, the rest under 3 ms per collector).
- machine(), nothing changed: warm 48 ms (7,049 stat calls across 15 projects, 62 ms under cProfile).
- snapshot cold: 5.6 s, of which stats (the moon store read, 570k JSON lines in moonscale.status) is 5.0 s.
- lanes: a miss costs 60 ms (autonomy read once per build now; before, once per lane: 125 reads).
- board: a miss costs about 155 ms (part_loop's redaction of the Raw request text, the brief parse on a cold memo).
- Idle visible tab, 60 s, /proc/PID/stat (idle_cpu.py): 0.102 cores after the sig fix, 0.040 cores after the lanes fix.

## Top remaining costs (warm, per 10 s and per 2 s)
1. board and lanes miss every LIVE_S = 10 s: about 215 ms per 10 s (their git and process state has no brief write to key on).
2. machine() poll every 5 s: 48 ms, mostly the brief sig stats.
3. snapshot build per 2 s stream event: about 37 ms, mostly the sig stat pass and jobs.

Target 0.02 cores is not reached (0.040). The levers left change what the page shows (a longer LIVE_S) or need a
cheaper redaction of brief text; see ANDON.md.
