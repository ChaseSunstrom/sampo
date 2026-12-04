---
id: T-4318
type: FEATURE
tier: XL
status: planned
priority: normal
scope: []
depends_on: [T-4314, T-4316, T-5216, T-5217, T-5218, T-5219, T-5220, T-5221]
source: user
created: 2026-11-11T16:55:58Z
updated: 2026-11-26T01:50:47Z
parent: T-4233
batched_in: T-6730
---
# Smaller and as able
## Raw request
> Milestone m6 of T-4233 (PROGRAMME 2 Local minds: small local models finish real tasks alone (the AI architecture)): Smaller and as able. Outcome: a time-boxed research milestone reports numbers: a Smith actor distilled from verified runs, the best model this machine can serve, compression experiments
## Interpretation
a time-boxed research milestone reports numbers: a Smith actor distilled from verified runs, the best model this machine can serve, compression experiments
This milestone is part of T-4233's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4318.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a time-boxed research milestone reports numbers: a Smith actor distilled from verified runs, the best model this machine can serve, compression experiments
- [ ] sampo smaller serve records each local profile's footprint (size, share in VRAM), load seconds and prompt and generation tokens per second from the server's own counters, under the GPU lease, and records a model too big for this box as cannot-serve without loading or pulling it — verify with `python3 plugin/tests/run.py test_smaller_serve`
- [ ] sampo smaller pick names the best model this machine can serve: the highest held-out pass rate from exam gap rows among profiles that fit and reach the speed floor, with its Wilson bound, and lists each unscored profile with the exam command that scores it — verify with `python3 plugin/tests/run.py test_smaller_pick`
- [ ] sampo smaller squeeze BASE measures compression variants (quantisation levels made from an f16 or bf16 source, and named variant profiles such as a draft-model server or expert offload) with the same probe and the base's held-out scenarios, small bases first, and stops at the first variant whose paired pass rate falls more than the margin under its base — verify with `python3 plugin/tests/run.py test_smaller_squeeze`
- [ ] sampo smaller report files the research note smaller-report inside a time box: the distilled actor's paired held-out lift over its base (wins, losses, sign test p), the pick and the compression table, each part numbers or not-yet naming the command that makes them; after the box ends the note is final and --check exits 1 while a part has neither numbers nor a named blocker — verify with `python3 plugin/tests/run.py test_smaller`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4318, then sampo big check T-4318  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:58Z created
- 2026-11-19T05:04:25Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:12:09Z big expand: serve=T-5216, variant=T-5217, speed=T-5218, pick=T-5219, squeeze=T-5220, report=T-5221
- 2026-11-19T06:23:10Z expanded by the milestone planner workflow: serve=T-5216 variant=T-5217 speed=T-5218 pick=T-5219 squeeze=T-5220 report=T-5221; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number
- 2026-11-26T01:50:47Z batched into T-6730
## Follow-ups captured
## Design
note: the finished milestone is one verb, sampo smaller, whose numbers answer three questions inside a time box: does a Smith actor distilled from verified runs beat its base held out, which model this machine serves best, and how far compression goes before the held-out pass rate drops
interface: plugin/lib/sampo/smaller.py (shim plugin/lib/fmsmaller.py) holds the verb sampo smaller ACTION with actions serve, pick, squeeze and report; no action calls a Claude model; serve and squeeze call only loopback local servers, under the GPU lease models.py already keeps (_gpu_take, _gpu_give)
interface: serve rows, one JSON line per probe in the state dir research/models/serve.jsonl: at, profile, model, base_url, size_gb, vram_share, load_s, prompt_tps, gen_tps, counters (server or wall), fits, why
interface: tokens per second come from the server counters where it reports them (Ollama api/chat eval_count over eval_duration and prompt_eval_count over prompt_eval_duration, load_duration for load seconds, llama.cpp timings), else the wall clock, marked as such; VRAM share from Ollama api/ps size_vram over size; card memory from nvidia-smi memory.total queried the way jeffexport.busy_gpu queries it
interface: held-out pass rates come only from exam gap rows (louhi.gap_load: run, profile, pass, n, closed, answered); two profiles are compared paired, on the scenarios both answered in one run, with callcards.sign_test for p and models.wilson_lower (hits = closed, n) for the bound
interface: quantised variants: models.quant_variant(profile, level) beside models.context_variant makes BASE-LEVEL with ollama create --quantize from an f16 or bf16 source (api/show details.quantization_level) and records the variant profile (the base fields, model swapped) in FOREMAN_HOME/models-variants.json; models.resolve(name) reads that file after models.json (models.json wins a name clash), while profiles() and configured() never list a variant, so no loop picks one up unasked
note: why the variants file: the exam Smith arm resolves its model by profile name (louhi._run_agent calls models.resolve, louhi.py near line 4650) and no code writes the user-edited models.json, so without it a squeezed variant could not be examined at all
interface: squeeze rows in research/models/squeeze.jsonl: base, variant, how (a quant level or a named variant profile), size_gb, gen_tps, pass, base_pass, n, wins, losses, kept, stop
interface: the box and the actor pair live in research/models/smaller.json (start, days, actor, base); the report is the research note smaller-report (sampo research show smaller-report) plus one ledger event smaller_report carrying its numbers, so a later sampo measure (T-5005, in a lane) can read them
decision: the box is 14 days from the first report unless --days sets it once; after its end the note says final, and a part without numbers names its blocker task and the command that would make its rows
decision: report --check inside the box exits 1 while any part lacks numbers; after the box it exits 1 only while a part has neither numbers nor a named blocker task
decision: a model too big for this box (size over card memory plus most of free RAM) is recorded cannot-serve without loading it; nothing is ever pulled, deleted or downloaded
decision: the best served model is the highest held-out pass rate among profiles that fit and generate at least the floor (default 8 tokens per second, --floor), ties broken by the Wilson lower bound and then speed; a profile with no gap row is listed unscored with the exam command that scores it (sampo exam gap needs a reference arm on the run)
decision: pick reads each profile newest gap row; rows from different runs are not paired, so when the leader and the runner-up come from different runs the pick says unpaired and names both runs, and where one run holds both it adds their paired wins, losses and sign test p
decision: squeeze makes quantisation variants only through models.quant_variant (an already quantised source is refused, named), takes other compressions (a llama.cpp server with a draft model, expert offload) as named models.json profiles, runs the smallest base first (T-3012), and stops descending at the first variant whose paired pass rate falls more than the margin (default 5 points) under its base
decision: squeeze answers each variant on its base gap row run and answered ids (louhi.run_agent with split holdout and ids, as louhi._loop_profile does), so gap_save pairs it against that run reference with no new Claude arm
decision: no default changes here: a tuned or squeezed model stays a profile the bench measures; the default local profile and arm come from m1 measured rows
decision: tests use a fake loopback server, a fake ollama binary, a fake nvidia-smi and an injected exam runner; FOREMAN_NO_LOCAL_MODELS keeps the box own servers out of every test
note: who makes the real numbers: once the children land, the milestone itself runs sampo smaller serve and pick on this box and squeeze on the smallest f16 or bf16 base it already holds (local servers only, under the GPU lease), then files the report; only the actor part waits on T-2971, so serve and pick numbers do not wait on the deferred and blocked research tasks
relied: T-2995 (done) keeps green Smith journals and exports them as traces (plugin/lib/sampo/traces.py, test_traces): the verified runs
relied: T-2971 (deferred, approved; revisit 2026-11-24) distils the actor: the --sft LoRA runner in the Jeff venv, the Ollama import, the 27B farm on train scenarios, tuned against base on the held-out split; the report reads its gap rows
relied: T-2996 (blocked on T-2878 and T-2971) is the later research run on these instruments: bases measured, deploy probe, adapter lift, speed, data licences, the latent probe
note: T-3011 (captured) is the big-MoE arm (expert offload, EAGLE drafts, expert-aware compression); it runs as squeeze variant profiles only after the small grid holds (T-3012); T-2886 measures decision backends latency, not generative serving, so serve does not repeat it
note: external dependency: T-3516 (active lane) rewrites the MASTER.md module index and docs/map/files-lib-1.md; serve adds one MASTER.md bullet and variant one files-lib-1.md line, so each names T-3516 and merges as one line
note: review (2026-11-18): serve was six files and about 350 lines, so it is split into serve (home and footprint) and speed (counters under the lease); the variant maker moved into models.py as its own child, which runs beside serve; the MASTER.md bullet is now in serve files instead of a widened scope
note: not grounded: whether ollama create --quantize and a llama.cpp draft-model server work on this box; the children fake both, and the real run records a failure as that part blocker
## Breakdown
[serve] The serve probe home and footprint: each local profile size and VRAM share, and cannot-serve for a model too big for this box
type: FEATURE
tier: M
files: plugin/lib/sampo/smaller.py, plugin/lib/fmsmaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller_serve.py, docs/map/files-lib-4.md, MASTER.md
covers: 2
criterion: sampo smaller serve writes one row per local profile with its size and VRAM share from Ollama api/tags and api/ps, records a model whose size passes card memory plus most of free RAM as cannot-serve without loading or pulling it, and the new module is shimmed and mapped :: python3 plugin/tests/run.py test_smaller_serve test_docs test_rename_aliases
step: failing tests on a fake loopback Ollama (api/tags, api/ps), a fake nvidia-smi and meminfo, and an oversized model the fake server sees no load or pull request for; then smaller.py with the footprint rows and the sampo smaller serve verb in cli.py
step: the fmsmaller.py shim, its docs/map/files-lib-4.md entry and its one bullet under the MASTER.md plugin/lib modules index (test_docs, test_rename_aliases); T-3516 rewrites that index in its lane, so the bullet stays one line

[speed] Load seconds and tokens per second from the server own counters, under the GPU lease
type: FEATURE
tier: M
files: plugin/lib/sampo/smaller.py, plugin/tests/test_smaller_serve.py
after: serve
covers: 2
criterion: each serve row carries load seconds and prompt and generation tokens per second from the server counters (Ollama load_duration, prompt_eval and eval counts over their durations, llama.cpp timings), else the wall clock marked wall, measured only while the GPU lease is held, and a lease held elsewhere waits or skips with its reason instead of probing :: python3 plugin/tests/run.py test_smaller_serve
step: failing tests on the fake server api/chat counters, a fake llama.cpp timings reply, a reply with no counters (wall) and a lease held by another call; then the probe in smaller.py wrapped in models._gpu_take and models._gpu_give

[variant] Quantised variants an exam can run by name
type: FEATURE
tier: M
files: plugin/lib/sampo/models.py, plugin/tests/test_models_quant.py, docs/map/files-lib-1.md
covers: 4
criterion: models.quant_variant makes BASE at a quantisation level with ollama create --quantize from an f16 or bf16 source only (an already quantised source refused, named, read from api/show), reuses a variant api/tags already lists, records it in FOREMAN_HOME/models-variants.json, and models.resolve finds it by name while profiles() and configured() never list it :: python3 plugin/tests/run.py test_models_quant
step: failing tests with a fake ollama binary, a fake loopback api/show and api/tags and a temp FOREMAN_HOME: an f16 source made at q4_K_M, a q4 source refused, a listed variant reused, a resolve by name, a models.json profile of the same name winning, profiles() without the variant
step: models.quant_variant beside context_variant (the same Modelfile and argv shape, the same ModelError naming the manual command), the variants file read in resolve, and one fmmodels line in docs/map/files-lib-1.md

[pick] The best model this machine can serve
type: FEATURE
tier: S
files: plugin/lib/sampo/smaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller_pick.py
after: speed
covers: 3
criterion: sampo smaller pick ranks served profiles by held-out pass rate from exam gap rows among those that fit and reach the floor, names the best with its Wilson bound, says unpaired with both runs when the leader and runner-up rows come from different runs, and lists each unscored profile with the exam command that scores it :: python3 plugin/tests/run.py test_smaller_pick
step: failing tests on fixture serve and gap rows (a fast weak model, a strong one under the floor, an unscored one, a tie, a leader and runner-up from different runs); then smaller.pick writing research/models/serve-pick.json and the pick action

[squeeze] Compression experiments held to a held-out stop rule
type: FEATURE
tier: M
files: plugin/lib/sampo/smaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller_squeeze.py
after: pick, variant
covers: 4
criterion: sampo smaller squeeze BASE descends the quantisation levels through models.quant_variant, probes each with the serve probe, answers the base held-out scenarios on the base gap row run through an injected exam runner, measures named variant profiles beside them, refuses a larger base before a smaller one has rows, and stops at the first variant whose paired pass rate falls more than the margin under its base :: python3 plugin/tests/run.py test_smaller_squeeze
step: failing tests with a faked quant_variant, a fake runner and fixture gap rows: a q4 that holds, a q3 that drops past the margin and ends the descent, a quantised source refused, a named draft-server profile measured beside them, a larger base refused first
step: smaller.squeeze and its rows; the real runner is louhi.run_agent with split holdout and the base row answered ids, as louhi._loop_profile calls it

[report] The time-boxed report: the actor lift, the pick and the compression table
type: FEATURE
tier: M
files: plugin/lib/sampo/smaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller.py, docs/map/files-lib-4.md
after: squeeze
covers: 5
criterion: sampo smaller report files the research note smaller-report with the distilled actor paired held-out lift over its base (wins, losses, sign test p), the pick and the squeeze table, each part numbers or not-yet with its command, final after the box ends; --check exits 1 inside the box while a part lacks numbers and after it while a part has neither numbers nor a named blocker :: python3 plugin/tests/run.py test_smaller
step: failing tests on fixture rows and a frozen clock (inside the box, after it, a part missing, an actor pair with no common scenarios), plus one end-to-end test from a fake server serve rows through pick and squeeze to the note
step: smaller.report, the box in research/models/smaller.json, the smaller_report ledger event; the docs/map entry names all four actions
## Integration
criterion: the whole verb works on fakes end to end, the variant maker resolves by name, and the new module is shimmed and mapped :: python3 plugin/tests/run.py test_smaller_serve test_smaller_pick test_smaller_squeeze test_smaller test_models_quant test_models test_docs test_rename_aliases
covers: 1
criterion: the time-boxed report on this project names numbers for all three parts, or after the box a blocker for each part without them :: sampo smaller report --check
covers: 1
## Children
serve → T-5216  The serve probe home and footprint: each local profile size…  (block 903b6c9f)
variant → T-5217  Quantised variants an exam can run by name  (block 86a6a74e)
speed → T-5218  Load seconds and tokens per second from the server own coun…  (block ddafbc3a)
pick → T-5219  The best model this machine can serve  (block c417e980)
squeeze → T-5220  Compression experiments held to a held-out stop rule  (block bbb7468a)
report → T-5221  The time-boxed report: the actor lift, the pick and the com…  (block e8f2a656)
