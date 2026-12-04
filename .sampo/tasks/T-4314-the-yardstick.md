---
id: T-4314
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-5203, T-5204, T-5205, T-5206, T-5207]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:47Z
parent: T-4233
big_branch: big/T-4314
big_cut: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
batched_in: T-6730
---
# The yardstick
## Raw request
> Milestone m2 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): The yardstick. Outcome: one bench runs the same tasks on local models and on Claude through Sampo (this project's closed tasks replayed, SWE-bench and Terminal-Bench slices); the gap per task kind is the number every other milestone moves
## Interpretation
one bench runs the same tasks on local models and on Claude through Sampo (this project's closed tasks replayed, SWE-bench and Terminal-Bench slices); the gap per task kind is the number every other milestone moves
This milestone is part of T-4233's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4314.
## Assumptions (confidence)
## Acceptance criteria
- [ ] one bench runs the same tasks on local models and on Claude through Sampo (this project's closed tasks replayed, SWE-bench and Terminal-Bench slices); the gap per task kind is the number every other milestone moves
- [ ] the yardstick reads this project closed tasks replayed (the long exam graded goals: smith on a local profile, foreman and plain as Claude) as kind replay:SIZE, keeps Haiku rows off the Claude side, and gap with paired on counts only tasks both arms ran — verify with `python3 plugin/tests/run.py test_yardstick_replay`
- [ ] sampo bench yardstick pin keeps one task set (SWE ids, Terminal-Bench ids, a long exam run) and sampo bench yardstick run --arm local or --arm claude runs exactly that set through the existing runners, skips a suite it cannot run with its reason, and records a paired gap — verify with `python3 plugin/tests/run.py test_yardrun`
- [ ] sampo measure yardstick-gap, yardstick-gap:KIND and yardstick-suites read the newest recorded gap in the window (gap in percentage points) and exit 1 past --max, under --min or with no row — verify with `python3 plugin/tests/run.py test_measure_yardstick`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4314, then sampo big check T-4314  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-18T20:59:41Z slice: T-5006 Yardstick core (gap per kind)
- 2026-11-18T20:59:43Z slice: T-5009 Yardstick verb (after T-5006)
- 2026-11-19T05:04:27Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:11:58Z big expand: c1=T-5203, c4=T-5204, c2=T-5205, c3=T-5206, c5=T-5207
- 2026-11-19T06:22:59Z expanded by the milestone planner workflow: c1=T-5203 c4=T-5204 c2=T-5205 c3=T-5206 c5=T-5207; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number. note: deadlock, c2 c3 c4 c5 wait on T-5009, whose inferred dep names T-4314; veto it with sampo relate --drop T-5009 T-4314
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
## Design
decision: m2 of T-4233. Done means one pinned task set (this project closed tasks replayed by the long exam, a SWE-bench Verified slice, a Terminal-Bench slice) runs on a local model and on Claude through Sampo with one verb, the yardstick reads every row, and the paired gap per task kind is a recorded number any milestone holds with sampo measure
decision: relied on, not redone: T-2258, T-2262, T-4424 (done) sampo exam long replays a closed task from its base commit with its added tests hidden; arms smith (sampo code on a local profile), foreman (Claude through Sampo), plain (Claude alone); graded lines go to the root tower research/genesis/exam.jsonl as tier long, one goal per task id with true_done (plugin/lib/sampo/long.py grade, rune.exam_line)
decision: relied on, not redone: T-3746, T-3747 (done) sampo bench swe and sampo bench tbench run SWE-bench Verified and Terminal-Bench through Smith on any model profile; picks are deterministic and --ids / --only pin the tasks (plugin/lib/sampo/bench_swe.py pick and run ids=, plugin/lib/sampo/benchtb.py pick and run_bench only=)
decision: relied on, in a lane: T-5006 plugin/lib/sampo/yardstick.py rows, arm_of, gap, table over bench cases, SWE results.jsonl and tbench results.json; T-5005 plugin/lib/sampo/measure.py, sampo measure NAME with its MEASURES registry
decision: relied on, planned: T-5009 sampo bench yardstick prints the gap table and appends one row to the state ledger bench/yardstick.jsonl; c2 records through it, c3 adds pin and run beside it
interface: a yardstick row keeps the T-5006 shape {suite, run, project, id, kind, arm, model, harness, passed, at}; kind is suite:inner (swe:REPO, tbench:CATEGORY, cases:TYPE, replay:SIZE)
interface: c1 adds suite replay: one row per graded long-exam goal from each project research/genesis/exam.jsonl (tier long); id is the goal task id, kind is replay: plus the tier of that task brief (S, M, L; ? with no brief, as long._tier reads it); harness sampo for smith and foreman, bare for plain; oracle and empty lines are skipped
interface: gap(rs, harness=None, paired=False); paired keeps per kind only the (suite, project, id) that both a claude row and a local row hold, so the gap is on the same tasks; table marks a paired table as such
decision: arm_of as T-5006 drafts it gives a non-loopback profile arm other, so the user's own LAN servers (models.json own true; three profiles here) would sit on neither side, and a session arm stamped default (long.run writes default when no --model is given) would too; c1 makes an own profile local and a foreman or plain line stamped default claude
decision: a Haiku row is a smoke signal (rune.smoke): arm_of gives it arm smoke, on neither side of the gap
interface: the recorded row (T-5009) is one JSON line in the global state dir at bench/yardstick.jsonl: {at, harness, paired, gap: {kind: {claude, local, claude_n, local_n, gap}}}; a row c2 records adds set (the pin at) and models {claude, local}; gap values are fractions, the measure shows percentage points
decision: the gap c2 records counts only the rows of the newest yardstick run of each arm (its run ids and model) on the pinned ids, so an unrelated bench run or a second local model never moves the number
interface: the pinned set is the global state dir file bench/yardstick-set.json: {at, swe: [instance ids], tbench: [task ids], replay: a long exam run id}; pin picks with bench_swe.pick and benchtb.pick, run reads the set and never picks again
interface: sampo bench yardstick run --arm local|claude [--model PROFILE] [--suites swe,tbench,replay]: local runs Smith on a local profile (the smith arm for replay); claude runs Smith on an anthropic-kind profile for swe and tbench and the foreman arm for replay; harness sampo only; a suite that cannot run (no docker, no profile or key, no pinned ids, over budget) is skipped with its reason in the run record bench/yardstick-runs.jsonl; the run ends by recording the paired gap
decision: long.run caps a session arm at 3 goals unless a limit is given (its spend guard); the claude replay passes a limit of every pinned goal, and long.run budget check (exam-arm) still guards the spend
decision: the claude arm checks the bench budget (sbudget.check) before it starts, as sampo bench models does; run refuses while Sampo is paused (c.refuse_if_paused, as the bench verbs that spend do); pin and the table only read
interface: measure names yardstick-gap (the all row), yardstick-gap:KIND (one kind) and yardstick-suites (suites with a paired, non-empty gap in the row); the value comes from the newest row with paired true in the window (an unpaired row from the plain verb is passed over), gap in points; --max and --min bound it as for the minute measures
decision: bench cases (claude -p only) stay a Claude-side reading; the closed-tasks half of the gap is the replay suite, where smith and foreman answer the same goals
decision: local-runs rows (T-5017, the five measured tasks of m1) stay the score of T-4313; the yardstick does not read them, unlike the T-4233 interface line, because those tasks have no Claude run of the same task and a paired gap would drop them; the replay suite is where a local and a Claude arm answer the same closed tasks
decision: waves: c1 and c4 share no file and run first; c2 after c1, c3 after c2, c5 after c3 and c4; docs/map/files-lib-4.md is c1 then c2; plugin/tests/test_yardrun.py is c2 then c3
decision: tests use temp state dirs with fixture rows and fake runners; no test pulls an image, starts docker or calls a model
note: risk: the claude arm for swe and tbench needs an anthropic-kind profile and its key; without one those suites are skipped with their reason and Integration criterion 2 stays red until a key is set; SWE also needs its free-disk floor (bench_swe min-free-gb)
note: risk: T-3364 and T-3365 lanes change bench.py (about 140 and 170 lines, not a rewrite); c3 touches only the yardstick dispatch, so a conflict is small
## Breakdown
[c1] The yardstick reads the replayed closed tasks and pairs the arms
type: FEATURE
tier: M
files: plugin/lib/sampo/yardstick.py, plugin/tests/test_yardstick_replay.py, docs/map/files-lib-4.md
covers: 2
criterion: rows reads graded long-exam goals as suite replay with kind replay:SIZE; smith on an own or loopback profile is local, foreman and plain stamped default or a Claude name are claude; Haiku rows get arm smoke and sit on neither side; oracle and empty lines are skipped; gap with paired on counts only tasks both arms ran :: python3 plugin/tests/run.py test_yardstick_replay
step: write test_yardstick_replay on a temp state dir: exam.jsonl lines for smith on an own profile, foreman stamped default, plain, oracle and a Haiku foreman line, a brief per goal for its tier; then the replay source in yardstick.py
step: arm_of gives smoke for Haiku and local for an own profile; add paired to gap and table; the replay suite on the yardstick line in docs/map/files-lib-4.md

[c2] yardrun pins one task set and runs it on either arm
type: FEATURE
tier: M
files: plugin/lib/sampo/yardrun.py, plugin/tests/test_yardrun.py, docs/map/files-lib-4.md
after: c1
covers: 3
criterion: yardrun.pin writes one set; yardrun.run on arm local and on arm claude hands the same SWE ids, Terminal-Bench ids and long exam run to fake runners (the claude replay with a limit of every pinned goal); a suite that cannot run is skipped with its reason in the run record; the recorded gap is paired, counts only the newest run of each arm on the pinned ids and names both models :: python3 plugin/tests/run.py test_yardrun
step: write test_yardrun with fake bench_swe.run, benchtb.run_bench, long.run, long.grade and a fake budget check, then yardrun.pin, yardrun.run and the run record
step: record the paired gap row through the T-5009 ledger and add the yardrun line to docs/map/files-lib-4.md

[c3] sampo bench yardstick pin and run on the command line
type: FEATURE
tier: M
files: plugin/lib/sampo/cli.py, plugin/lib/sampo/bench.py, plugin/tests/test_yardrun.py
after: c2
covers: 3
criterion: sampo bench yardstick pin and sampo bench yardstick run --arm local or --arm claude reach yardrun with their flags and print the set and the run record (or --json); a bad --arm is a usage error; run is refused while Sampo is paused; plain sampo bench yardstick still prints the table :: python3 plugin/tests/run.py test_yardrun
step: add a CLI class to test_yardrun that calls the bench verb in process with yardrun patched, then the pin and run sub-verbs under the yardstick parser in cli.py and their dispatch in bench.cmd_bench

[c4] The gap is a measure every milestone holds
type: FEATURE
tier: M
files: plugin/lib/sampo/measure.py, plugin/tests/test_measure_yardstick.py, docs/map/files-lib-3.md
covers: 4
criterion: sampo measure yardstick-gap, yardstick-gap:KIND and yardstick-suites read the newest paired recorded row in the window (an unpaired row is passed over), print points, exit 1 past --max, under --min or with no row, and an unknown kind is a usage error naming the kinds :: python3 plugin/tests/run.py test_measure_yardstick
step: write test_measure_yardstick on a temp state dir with recorded rows (paired and unpaired, in and out of the window), then the file-backed measures and their unit in measure.py and the measure line in docs/map/files-lib-3.md

[c5] End to end from the pinned set to the measure
type: FEATURE
tier: S
files: plugin/tests/test_yardstick_whole.py
after: c3, c4
covers: 1
criterion: from fixture rows for both arms on three suites, pin, a run on each arm with fake runners, the recorded row and sampo measure give yardstick-suites 3 and a yardstick-gap equal to the paired fixture gap :: python3 plugin/tests/run.py test_yardstick_whole
step: write test_yardstick_whole on a temp state dir: pin, run local and claude through the bench verb with fake runners, then sampo measure on the recorded row
## Integration
criterion: the yardstick suites stay green together, end to end from the pinned set to the measure :: python3 plugin/tests/run.py test_yardstick test_yardstick_cli test_yardstick_replay test_yardrun test_measure test_measure_yardstick test_yardstick_whole test_long test_bench_swe test_bench_tbench
covers: 1
criterion: a real recorded run paired both arms on all three suites in the last two weeks :: sampo measure yardstick-suites --min 3 --window 14
covers: 1
## Children
c1 → T-5203  The yardstick reads the replayed closed tasks and pairs the…  (block 0e2cba1e)
c4 → T-5204  The gap is a measure every milestone holds  (block 3053d7f0)
c2 → T-5205  yardrun pins one task set and runs it on either arm  (block 61d61a24)
c3 → T-5206  sampo bench yardstick pin and run on the command line  (block 5ae9cb17)
c5 → T-5207  End to end from the pinned set to the measure  (block 53fc5cbc)
