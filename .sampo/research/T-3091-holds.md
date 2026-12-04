# T-3091: the self-change gate's holds of 2026-11-04/05

## What was recorded at the time (task log, 2026-11-05)

The last 8 holds (T-3023, T-3026 three times, T-3029, T-3034, T-3053, T-3047) each named a different hook, at +16% to +40%.
T-3026's three runs held on three different sets of hooks; in one of them every hook was up about 35% together.
Reading at the time: the environment, not the branches. A real regression rises in the same hooks across pairs, and relative to the other hooks.

## What was not done, and why

The per-lane bench this task first asked for (each held hook benched on base and branch at load under 4, ten runs, three pairs, and profiled on the branch) was never run.
By 2026-11-15 the three lanes the task names (T-3034, T-3047, T-3053) had merged long before and their branches no longer exist as separate trees, so the bench cannot be made after the fact.
No function-level cost was ever shown for any of the eight holds. None of them is proven to be noise by a profile either: the finding rests on the pattern above.

## What was built instead (2026-11-15)

- The gate already required a rise in the same hook in all three interleaved pairs (T-2992, T-3131). Seven of the eight holds showed in only two pairs and pass under that rule alone.
- New: a hook is allowed the base's own CPU spread across its benches (capped at 0.30), and on a base that ran loaded in every pair a shared rise is divided out only up to 1 + the base's median spread.
- A review found the first version's divisor unbounded: a real regression shared by most hooks was excused on a loaded bench. With the bound, these are held in tests: every hook +40%, 3 of 5 hooks +50%, 9 of 16 hooks +40%, one loaded pair of three.
- The one reconstructed hold that reaches the new code (T-3026, every hook +35% together on a loaded bench) is still held after the bound. The fixture cannot tell the machine from a shared slow import, so holding it is the safe verdict.
- Every hook the allowance excuses is logged (hook, raw rise, divisor, bar) and counted on one line of the gate's output.

## Limits

The fixtures are reconstructions from the task log's numbers, not recorded benches. The spread comes from three samples.
