# T-1331 re-brainstorm round (2026-11-08): past the 8 newest earlier ideas.md

Run: sampo ideas --rounds 2 --dry 3 --seen-latest 8 --model haiku, 4 lenses (user value, unspoken needs, reliability, blind spots), pack from sampo mission. Output: research/brainstorm-20261108-123455 (71 new distinct ideas; 2 lens calls failed on format).

Grounded 14 of the 71 against the code (grep), the rest by their own "near T-" tags and by kind:
- already done or near done: replay idempotence by tree hash (T-3176), ledger roll (T-1457), infra proof (T-3897), README figure diff (T-3703/T-2504), conductor mail expiry (bus.py keeps 500, fresh-all 15 min), merge-train ref move (T-3544), recovery of lanes (lane recover --all, RECOVERIES_MAX)
- rejected against the user's standing direction: gate session launches on kernel pressure (PSI is read only by doctor; the user wants CPU left uncapped, T-3757 measures it instead)
- "zero means zero in every budget check": looked real (bench.py:1122 `budget or 3.0`), but --budget 0 is rejected there anyway, and triggers.over_budget treats 0 as unset on purpose: no gap
- reliability-engineering patterns for one machine (CRDT ledger, quorum read, flap damping, supervisor trees, wait-for graph, cgroup per lane): large effort, no failure on record that they would have stopped
- unverified (not grounded): the 40 or so remaining reliability and blind-spot titles; none stood out as a failure seen in the ledger

Yield of real value: 0 confirmed, at most 2 plausible (read-back of ledger appends, a staleness line per scheduled job on the Board) from the 14 grounded: under the stop line of about 3. Verdict: dry for fm code at this depth; the next round is worth a run only after a model-free signal (a repeated failure or a user steer) names an area.
