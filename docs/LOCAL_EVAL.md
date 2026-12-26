# Local repair evaluation · 2026-12-15 UTC

## December 21 · Supported backends by role

Use `sampo roles` or `sampo roles --json` to see which roles have a Claude CLI path, which of those currently require Claude and which have another supported route. Check the actual assignment, profile, installed tools, active holds and budget before a run. The command makes no model requests. It does not change routing. A local route alone says nothing about its quality. A new route still needs the held-out comparisons below.

The hook matrix is independent. An adapter with no Stop event cannot run Sampo's drive-on and completion checks at the end of a turn. The installation report identifies this limitation for OpenCode. Gemini CLI has the event: its AfterAgent hook.

## December 20 · T-14516 remains open

The 60 stored rows at `research/callcards/t4838-bench.jsonl` cover 30 scenarios per arm on a local host. Turning cards on gave two wins and three losses. The target is at least three net additional wins. This is the existing historical experiment. No model ran during the new card checks.

| Metric | Cards off | Cards on |
|---|---:|---:|
| Passed | 11 / 30 | 10 / 30 |
| Classified false done | 8 | 12 |
| Timeouts / loops | 6 / 2 | 3 / 2 |
| Tokens, all attempts | 13,470,176 | 15,959,392 |
| Tokens per pass including failed attempts | 1,224,561 | 1,595,939 |
| Summed seconds | 14,463.1 | 12,546.5 |

With cards enabled, 24 scenarios had at least one successful card call. Only ten passed the task. Require an independent final check before crediting work. The [card replays](BASELINE.md) test scope, lookup and edits. They cannot substitute for a new paired task experiment. Preserve the same held-out Sampo-only assignments, judge, model version and token limit in both arms. Count false completion, latency and total spend including failures. Leave the scheduler and models held until release.

## December 19 UTC · Why the four-billion-parameter worker stopped

Two private CPU trials used Qwen3.5 4B on four pinned cores. Both used 2,401 Sampo blobs at 90b8b08ba7, an 8,192-token context, a disposable Git repository in a network namespace and an independent judge. Each task asked for one change in `bench_swe.grade`, counting each eligible PASS_TO_PASS identifier once. The unmodified negative control failed five of eight checks. The reference passed eight. No live credentials, other projects, remote inference or task credit were involved.

| Trial | Observed replies | Elapsed | Peak sampled memory | Result |
|---|---:|---:|---:|---|
| OpenAI-compatible loopback, eight inference threads, 768-token answer cap | ping only (28.65 s) | 156.99 s | 7,005 MiB | first coding call timed out |
| Native Ollama, four threads, thinking disabled, 384-token answer cap | ping (3.90 s) and eight coding replies | 215.10 s | 5,629 MiB | cumulative token stop |

Private evidence is in the two `canary4762` and `canary4762-native` directories under the flow checkout's scratch folder. Inspect `run12/receipt.json`, `run12/local.out`, `run12.out`, `run12.load` and `run12.judged`. A missing CPU reservation file blocked one preflight before inference. I restored access to the host reservation rule for the supervisor only. The two model samples each ran once. They changed several parameters together. These data cannot isolate thread count, protocol or generation length as the cause of the timing difference.

The eight completed coding calls had p50/p95 of 22.83/36.68 s using the flow report's lower order statistics. Maximum was 41.78 s. They spent 35,837 input and 399 output tokens. Including the ping, 36,250 total tokens crossed the private relay's 36,000-token stop, evaluated before the next request. The first trial has unknown usage for its timed-out call. Neither returned a candidate. The judge rejected unchanged files before running candidate tests in both cases. Zero of two returned verified patches. Tokens per success are undefined.

The native event trace counted eight reads, seven covered rereads and four duplicate notices. It showed old lines being restored after context cuts between duplicate notices. Three exactly matching arguments arrived only at the end, when the default small-task budget also directed the next turn toward an edit. A synthetic replay in `test_code_loop_break.ForcedEdit` models the same interleaving with disposable source lines. Its action prompt moves one turn earlier, from after eight reads to after seven. A simpler replay with three different overlapping ranges moves it to after four. Neither replay predicts the next answer. Real capability and cost need a fresh task because the newly integrated branch itself changes the grading function.

For the next local experiment, reserve room for at least one edit and one test before admitting more observations. Pin model, threads, context, output ceiling, inputs and judge. Vary one setting per paired trial. Reject unchanged bytes and unexpected paths. Publish successes, timeouts and usage separately, including any spill beyond a limit. Keep the current model controls and worker hold until a supervised route can produce and independently verify a correct return.

## December 18 UTC · Automatic profile binding

A synthetic watcher selected a keyless loopback endpoint and a model ID. In the private child home, `models.resolve("local")` raised UnknownProfile before inference on e7544006a7. The watcher had learned the endpoint and model but its child only received a copied profile list. This can explain zero-token comparisons. Historical losses have several possible causes and their exact attribution is unknown.

The T-14493 merge cdde3073f pins the automatic child to the validated endpoint and advertised model. An identically named stale profile cannot redirect the request or introduce credentials or CLI fallback. Existing named relay profiles retain their configured model. The private probe refuses a disabled endpoint, remote or credential-bearing URL, missing model ID, cloud tag or control character. The comparison still starts at an independent base and requires a successful guard replay.

Run `python3 plugin/tests/run.py test_local_shadow` in the isolated Sampo test environment. 152 cases passed and 21 Seed and Launch checks passed separately. All routing examples used fixtures. Neither a live Basalt inference nor a cost or quality comparison was made. Measure accepted builds with usable token evidence on the paired workload before promoting a route.

## December 17 UTC · Benchmark integrity

The previous scorer could mix two unmatched grades in 21 synthetic pairs and turn a holdout miss into a future training request. The current scorer compares the same run, scenario and bounded model label. Both arms must have a literal Boolean grade and no error. In the fixture only 19 pairs qualified. The group with ten pairs met the reporting floor and the smaller group did not. A cached answer is not a new model call. The changes protect future captures. Review earlier exposure before declaring a fresh test set.

Next, freeze unseen Sampo tasks from five strata covering planning, repair, review, orchestration and integration. Use ten or more distinct tasks per stratum and repeat matched seeds with the same model, temperature, token cap, tool policy, time limit and verifier. Include direct and assisted arms with randomized order. Keep a separate untouched confirmation split. Record parse failures, grades and infrastructure errors separately. Include the originals in the denominator when reporting coverage. Compare first-pass and final success, additional tool calls, unsafe proposals, retries, billable cost and actual local time per verified result. Promotion requires a held-out correctness gain without a new unsafe completion or higher cost per verified result. Use the stronger planner for ambiguous requirements and repeated diagnosis only where the measured gain covers its cost. No paid comparison has been authorized as part of this test.

These checks measure grading integrity. They supply no new model-quality score or equivalence claim.

## December 17 UTC · Small local planner

A direct plan request used to give every task the full rules and an unrelated sample identifier. In the sampled Sampo ledger 61 of 69 planning refusals involved missing entries. The revision supplies only validated task IDs, the rules for the missing fields, and a compact reading and decision format. An omitted subset gets just those IDs. The context check sees the same prompt. Neither the application gate nor the three-attempt limit changed.

I used the installed loopback Qwen3.5 4B, digest prefix d8b0f5e9760c, thinking off, seed 108, temperature zero and 4,096 context tokens. Every request was synthetic. No tool was available to the model. Alternating paired prompts used the same brief, active skeleton and runner line. The tests read the first entry per ID through serve._plan_doc and _fill_values. No output became a real task, command or receipt.

| Trial | Old | New |
|---|---:|---:|
| Simple fields, six groups of 1, 3, 2, 1, 1 and 4, required values | 0/12 | 11/12 |
| Same, relevant wording and a runner where required | 0/12 | 8/12 |
| Same, input plus output tokens | 6,155 | 2,518 |
| Medium plans, first six, no core.plan_gaps | 1/6 | 4/6 |
| Medium plans, second six, no core.plan_gaps | 6/6 | 4/6 |
| Medium plans, combined tokens | 9,533 | 6,821 |
| Medium plans, no gaps and exactly the requested keys | 0/12 | 8/12 |

The medium task already had checks and steps. Only Interpretation and Approach needed filling. Each set used four groups of 1, 2, 1 and 2 requests and a 1,600 token generation limit. The old prompt's extra keys do not disqualify a reply under the real parser. Check the no-gap counts first. The initial ID-only change passed 3/6 on the first set. One experimental wording passed 6/6 there but only 4/6 on the second. The retained compact format cut medium token use by 28.4% overall but lost two valid plans in the second set. A missing failure mode for option three was enough to invalidate both entries of a pair. Do not extrapolate to code quality, production costs, general intelligence or automatic routing. The old simple sample used 29.08 s with 9.17 s of model load and the new sample used 5.55 s warm. Cache warmth and machine pressure differed.

Local measurement files in the ignored recovery workspace are fill2291 for simple fields, fill2298 and fill2302 for the first medium set, and fill2305 for the second. Each JSONL row reports input, output, load time and scores. Experiments 2300 and 2311 use alternative wording. The accidental double prompt in 2310 was excluded. No history or private model answers are part of this checkout.

**The best model solved 5 of 12 attempts.** The 12 attempts repeat four Sampo helper repairs under three prompt conditions. Nobody solved the truncated-log parser. All four models were fallible on short, deterministic jobs even with the surrounding contract. Do not give any of them authority to certify their own repairs.

## Results on this PC

[All 48 measurements](local-eval-20261215.jsonl) include the model, case, condition, assertion counts, reported input and output tokens, final status and HTTP wall time. The original four functions fail at least one independent check each. Passing means every check for that case succeeded in the sandbox. Each cell gives full repairs out of four. The last two columns combine all three conditions and include misses.

|Local model|Request and source|Plus contract|Contract, failing example and terse output|Response p50 / p95 seconds|Tokens per full repair|
|---|---:|---:|---:|---:|---:|
|Qwen3.5 4B|0|0|2|1.171 / 3.367|2,146|
|Qwen3.5 9B|1|2|1|1.248 / 3.847|854|
|Gemma4 12B|1|1|1|0.658 / 7.365|1,331|
|Basalt Qwen4 35B A3B NVFP4|1|2|2|3.367 / 5.789|914|

|Condition|Repairs|Assertions passed|Truncated answers|Tokens|Tokens per full repair|
|---|---:|---:|---:|---:|---:|
|Plain|3/16|50/96|0|3,649|1,216|
|Focused|5/16|62/96|3|6,919|1,384|
|Reproduction|6/16|75/96|1|5,702|950|

The last condition spent 56% more tokens in total than plain prompts, solved twice as many, and used 22% fewer tokens per successful repair. A check and tighter output instructions changed together. The reproduction pass was warm. Initial requests include cold Ollama loads, while Basalt loaded separately. The timing data cannot isolate the effect of prompting. These are single trials with different tokenizers. Twelve attempts per model are too few to select a universal default. A model that solves a single function still needs independent coverage of the surrounding callers, concurrency and recovery behavior.

The parser had to reconcile multiple failure formats without treating an unfinished job as a failure. The incomplete-run case required exact prefixes and preserving timeout semantics. The replay case included overflow and invalid types. The accounting case required project isolation and an optional aggregate. The examples are small adaptations, with no private source, project tasks or other agents' work sent to models. Grading examples never appear in the request. A separate failing example on the original code is visible only in reproduction mode. The evaluator does not feed hidden failures back into a second attempt.

## Register a new local comparison

The 48 historical measurements predate registration. To reproduce the original protocol, inspect scripts/sampo_local_eval.py at 80af0e1f4b in a separate checkout. For new comparisons start with [the example plan](local-eval-plan.json). Run on Linux with bubblewrap, system Python and already installed weights. No downloads or server startup are part of the evaluator.

The example compares plain and reproduction prompts on the same local model. Keep the plan in version control before spending inference time. Include the exact local model, loopback port, prompt condition for each arm, pass requirements, decoy and stop limits. Use a separate plan per backend. The evaluator supports ollama and basalt. For an operator-started Basalt instance, supply SAMPO_LOCAL_EVAL_KEY in the process environment only if authentication is enabled. Never put that key into the plan. Verify the port belongs to the intended local server.

Previewing needs no service and makes zero model calls.

```sh
python3 scripts/sampo_local_eval.py --plan docs/local-eval-plan.json --dry-run
```

When the hold has ended and the registered server is available, take the plan digest from the preview. A change to either the plan or evaluator invalidates that digest. Keep complete standard output and check the exit code.

```sh
python3 scripts/sampo_local_eval.py --plan docs/local-eval-plan.json --port 11434 --execute "$PREVIEW_DIGEST"
```

The example pilot pairs two repairs with a correct control. Each arm must keep the control green and solve at least one repair. A failed pilot ends the experiment. A successful pilot contributes its repairs once, followed by the two remaining cases. There are at most ten requests. Each has a 30-second socket timeout and the evaluator checks elapsed time on return. Token totals are checked after each response, so the last response can exceed the budget. A truncated answer, unusable output, missing usage or budget breach stops the comparison. Each arm needs at least three of the four actual repairs for its final bar. A completed comparison can report that neither arm qualified. Results never change routing automatically.

All arms receive the same hidden checks for each case. The known-good control measures retained behavior only and never improves the solved count. This registration applies to the local helper comparison. Existing independent exam and passive shadow paths still use their own policies.

The RTX 5070 Ti had about 12.6 GiB free before loading. The measured Basalt 0.7.3 run used one slot, context 4096, direct PLE reads, NVFP4 KV, no speculative decoding or extended thinking, 8192 MiB RAM reserve, 2048 MiB VRAM reserve and a temporary 15 GiB service memory cap. It reported 9.8 GiB GPU plus 0.5 GiB RAM placement and 9.3 GiB of experts on SSD. The cgroup peaked at its limit. Across the comparison 189 GPU samples at 600 ms intervals peaked at 13,680 MiB used, 98% utilization and 292.69 W. The samples integrate to roughly 4.7 Wh for the whole GPU including desktop activity. No API charges or measured wall-power price. All models used temperature zero, a 512-token answer cap and no tools.

Early evaluator calibration rejected redundant math imports and explanatory text around one fenced function. It also treated 70.0 as unequal to 70. The published numbers come from a complete fresh run under one scorer at 80af0e1f4b. Tests cover these cases, the sandbox and original red functions. No timings or results from calibration enter the table.

## Deployment decision

Keep the current production model mapping. Use a short, reproducible failing check and adjacent behavior as context, then validate the patch independently. This session added exact failing test names to builder briefs and separated unrun checks. Neither activates a model. The next comparison needs full repository repairs on a held-out set, an authorized strong-model comparator, all retries charged and a blind review. A throughput claim requires real accepted work observed for a day.

## Direct local planning

The existing Claude launcher stays in effect unless models.json explicitly assigns a planning role. No override was installed during recovery. For a later Sampo-only comparison use a private copy of the existing file. Keep its other keys and choose profiles that are already configured. The following is an illustrative roles fragment. Replace the example names with actual profile names.

```json
{
  "roles": {
    "run-plan": "local-fast",
    "run-plan-strong": "local-strong",
    "working-set": "local-fast"
  }
}
```

The basic profile handles scope selection, fills and the first background planning attempt. Big planning and the second worker tier use the strong profile if present. Both must be named OpenAI-compatible loopback profiles. The planner makes one tool-free chat call for a request, rejects truncated replies and applies the same tracked-file and acceptance checks. Failed or invalid local routes never fall back to a paid child. One background planner at a time is admitted per pool. All explicit roles share one endpoint slot for the same base URL. An occupied slot defers planning without using a task attempt. The socket timeout is 120 seconds for planning and 90 seconds for file selection. This cannot enforce a wall-clock deadline against a trickling response. There is no child process to preempt. The scheduler owns retries. The client sends at most one inference request per direct attempt.

An own-server flag or a local address alone cannot justify zero cost. A self-hosted server verified to have no paid forwarding must match the entire SAMPO_UNMETERED_MODEL_URL to receive the exemption. Without that declaration Sampo checks the budget, uses the configured price when usage is available, and labels missing cost estimates. One pooled call produces one spend record with the participating tasks. Remove the three role entries to return to the previous routing.

The independent working-set setting selects the explorer that suggests files, symbols and tests. If that model is unavailable or its suggestions fail validation, Sampo uses the static selector and omits the note if no valid targets remain. The automatic route still permits Haiku on eligible projects if this key is absent. Omitting the planning keys also leaves the Claude planner active. Setting one role does not guarantee local-only execution of every other Sampo stage.

The 50-brief [sizing replay](BASELINE.md#task-preservation-and-missing-usage--december-15-utc) measures available room. Use the paired repair checks before selecting production profiles. With only one GPU, measure the cost of switching weights before assigning distinct models.

## Recovery pilot · December 15 at 17:15 UTC

Both installed Qwen models fell below the pilot threshold. No production routing change is justified. At revision 9268213f8f the [4B plan](local-recovery-4b-plan.json) and [9B plan](local-recovery-9b-plan.json) paired the same failure prompt with a second version that added a passing example. Only the added example varied for each task within a model. The order alternated by case. Each pilot included two new repairs based on Sampo, then a correct control. Every repair had six independent grading inputs distinct from both visible examples. The [trial log](local-recovery-20261215.jsonl) records all model calls, the original plan digests and the two stop decisions. It contains no generated code.

|Model|Prompt|Dependency checks passed|Journal checks passed|Repairs passing every check|Repair tokens|Control tokens|
|---|---|---:|---:|---:|---:|---:|
|Qwen3.5 4B|Failure|5/6|3/6|0/2|466|197|
|Qwen3.5 4B|Failure and passing example|5/6|5/6|0/2|519|197|
|Qwen3.5 9B|Failure|5/6|5/6|0/2|462|195|
|Qwen3.5 9B|Failure and passing example|4/6|5/6|0/2|520|195|

All four control responses passed 4/4. Each arm had to solve at least one whole repair to continue. Both experiments stopped at six calls before the four remaining repairs. Across the eight repair responses, 37 of 48 assertions passed. Seven responses got at least four checks right. Using partial credit as a completion signal would have accepted faulty work. The passing example increased repair tokens from 928 to 1,039 (12.0%) and added one passing check overall. Neither arm produced a complete fix. The sample contains only two distinct tasks. There was no measured frontier comparison and the aggregate log cannot tell which specific edge case failed.

The existing local Ollama server on port 11434 loaded one model at a time. Reported peak resident model VRAM sampled every second was 3.33 GiB for model digest d8b0f5e9760c and 5.62 GiB for 56671c2ab938. Both used a 4,096-token window and at most 512 generated tokens per request. Total calls took 5.832 and 9.683 seconds respectively, including the first load. Comparing per-arm timing would put the cold start on the failure-only arm. Total usage was 2,751 tokens including controls. Tokens per complete repair is undefined. Generated functions ran only in the evaluator sandbox with no project access. No answer was applied.

For T-3116, the [parallel trial](PIPELINE.md) observed four simultaneous scripted workers. One worker finished the tiny trial fastest. GPU memory samples from single-model inference do not establish a safe maximum for multiple concurrent coding agents. For T-6422, a working example remains useful context for review. It did not prevent these logic errors. Continue requiring independent acceptance checks and evidence of a successful real task before relaxing any gate.

## Shift lead and parallel inference · December 15 at 17:32 UTC

T-3116. The [measurements](local-lead-20261215.jsonl) contain three previews and all their local calls. First, 65042cdc11 tested keeping both installed Qwen models resident. Both answered the control correctly. Loading the second evicted the first. The two loads took 2.599 s and 5.845 s. The trial stopped after two calls and 376 tokens. A free VRAM reading alone cannot predict the serving policy. There was no service reconfiguration.

At 254aae5d57, each model had its own trial, one warm-up and 12 synthetic shift decisions per scheduling mode. The structured action menu covered intake, scheduling, repair, escalation, proof and delivery. Every pair used different cases on one resident model. The order of modes and the order within pairs were balanced. One model unloaded before the next one loaded.

|Model|Mode|Correct|Warm seconds|Correct decisions/s|Warm tokens|Minimum free VRAM sampled|
|---|---|---:|---:|---:|---:|---:|
|4B|Serial|9/12|0.9954|9.04|2,277|8,548 MiB across both modes|
|4B|Two requests|9/12|0.8630|10.43|2,277|8,548 MiB across both modes|
|9B|Serial|9/12|1.9116|4.71|2,337|5,966 MiB across both modes|
|9B|Two requests|9/12|1.4468|6.22|2,337|5,966 MiB across both modes|

Two concurrent requests increased observed correct answers per second by 15.3% on 4B and 32.1% on 9B in this short run. Cold loads, preflight calls, and sampling time are excluded. There were 9,604 tokens in the two single-model trials including warm-ups. Output was a single JSON action. A long plan, a patch and a verified delivery have different costs. These measurements do not justify raising production worker limits.

Both models missed the same three cases twice. With no owner, 4B said launch and 9B said repair. With missing acceptance checks, they said wait and verify. For a fully proven delivery with an unrelated failure elsewhere, they said launch and repair. Eligibility, deduplication and final proof remain Sampo's responsibility. Neither model met the 12/12 threshold. No decision ran a command or changed the queue.

Preview with `python3 scripts/sampo_lead_eval.py --single qwen3.5:4b`. The matching digest and `--execute` enable a bounded trial on an idle, already running loopback Ollama service. The source contains the questions, fixed model IDs, pressure gates and stop conditions.

## File selection

December 15, 17:42 UTC. The [two local trials](local-scope-20261215.jsonl) used 24 adapted Sampo repair descriptions. For each, list only files tracked on its parent revision. The adaptive list promotes filenames from the previous 150 non-merge changes. Compare with the implementation diff and intended test only after selecting candidates. Two test modules did not exist yet. This is retrospective and the descriptions are known. It does not measure general coding ability.

At 191c0c6745, each model saw the same 24 or 120 candidate names with alternating order of conditions and the same structured reply requirement. Input included the request and filenames, no code. A source hit requires all actual implementation files among up to two guesses. A test hit requires the correct test module in a single guess. An answer with an unlisted name fails. The controls explicitly identified both paths and passed. Times below sum individual warm HTTP calls and exclude controls.

|Qwen3.5|Files|All source paths /24|Test /22|Both /22|Tokens|Seconds|
|---|---:|---:|---:|---:|---:|---:|
|4B|24|7|3|0|7,697|8.066|
|4B|120|1|2|0|23,759|9.536|
|9B|24|4|5|1|7,740|11.981|
|9B|120|4|5|0|23,813|14.266|

Both paths were available in 8/22 short lists and 21/22 long lists. No trial produced the exact implementation set without extra files. Including controls, the trials used 63,289 local tokens. Broader retrieval failed to improve the paired decision. The larger production prompt was reversed at c531791e79. Only the evaluation retains that format. To inspect the original trials, run `python3 scripts/sampo_scope_trial.py --model qwen3.5:4b` at 191c0c6745 for a preview or use the corresponding 9b name. The tool checks the preview digest before inference.

## One correction from public checks

December 15, 17:50 UTC, 43cd2bf462. The [stopped trials](local-feedback-20261215.jsonl) used four Sampo helpers excluded by the earlier pilot stop. The first draft saw a contract, one failing example and one passing example. The evaluator ran those two plus three other public probes in isolation. One failed public assertion could trigger a single correction with the original draft. The diagnostic used the same formatter as the worker and a simulated noisy footer. An edit had to retain every public pass and add at least one. Six separate grading checks ran only after selection. All generated code stayed inside disposable sandboxes. Neither trial changed Sampo workers.

* The 4B control passed. Its first draft on the profile comparison passed 5/5 public and 6/6 hidden checks. The next task stopped with an invalid function or evaluator failure. This version cannot distinguish the two causes.
* The 9B control passed. On the profile comparison the revision stayed at 3/5 public and fell from 4/6 to 3/6 hidden. On the proof counter it stayed at 2/5 public and 2/6 hidden. Both drafts were kept. The next task stopped at the usage or truncation check.
* Original telemetry omitted usage on interrupted tasks. The completed records account for at least 487 tokens on 4B and 1,530 on 9B including controls. The totals are incomplete. Do not infer a success rate, promote a model or budget automatic retries from these runs.

Preview with `python3 scripts/sampo_feedback_eval.py --model qwen3.5:4b` from that revision. The frozen preview allows at most nine calls per model to the already running local server.

## Recover a named test

December 15, 18:06 UTC. At 431b898be9, append the name of the adjacent passing check from each historical case to both prompts. Use tracked files and history on the parent as before. Compare the 24 literal paths with the same list plus references recovered by the production context fitter. In 13 cases both views were identical, so they incurred no calls. Each of the other 11 had exactly one more visible test. The adjacent check was in the target module in all 11. This measures how well a planner follows a provided clue. The module name is given, and the paths of the actual implementation changes are withheld.

|Qwen3.5|List|All source paths|Test|Both|Tokens|Warm seconds|
|---|---|---:|---:|---:|---:|---:|
|4B|Original|3|0|0|3,839|3.917|
|4B|Named|4|9|4|3,905|3.823|
|9B|Original|3|0|0|3,814|5.482|
|9B|Named|3|11|3|3,889|5.405|

An unlisted path invalidates a selection. The original list lacked the named test in all 11 cases. With the extra file a joint answer was possible in eight. No response matched the exact implementation set without extras. Across the two models the paired change cost an additional 141 tokens in 22 selections. [The complete trial](local-adjacent-20261215.jsonl) including two controls used 15,727 local tokens. Preview with `python3 scripts/sampo_scope_trial.py --adjacent --model qwen3.5:4b`. This result supports keeping the named test visible. It cannot establish a change in deployment quality or the speed of an unattended worker.

## Source suggestions from named tests

December 15 at 18:12 UTC. At 714930a9d4, use the same 24 adapted repair descriptions and adjacent check identities as above. Include every case whose adjacent check has no same-name implementation and yields static import suggestions. This leaves 15 pairs per local model. All ranking inputs come from the pre-fix revision. The parent test is parsed locally. Only suggested tracked names enter the request. Both arms see the named test. The second also sees up to two inspection candidates in the repository facts and can select those names from its file list.

Two of the 15 intended regression modules were new. They count toward source coverage and tokens, and are excluded from the 13 test opportunities. The modules of the remaining tests are usually evident from the provided adjacent check. Any response with an unlisted name fails. A joint hit requires every changed source among up to two suggestions and the correct target test module. The [measurements](local-imports-20261215.jsonl) include all calls and controls. This is an exploratory comparison using known cases.

|Qwen3.5|Context|Source /15|Test /13|Both /13|Tokens|Warm seconds|
|---|---|---:|---:|---:|---:|---:|
|4B|Named test|5|11|4|5,270|5.377|
|4B|Test and source hints|12|12|10|5,780|5.416|
|9B|Named test|4|12|3|5,268|7.729|
|9B|Test and source hints|11|13|9|5,707|6.999|

Both models retained every former joint hit. Including all non-control requests, input plus output grew 9.0% from 10,538 to 11,487 tokens. Tokens per joint hit fell 59.8% from 1,505 to 605. The two controls bring total usage to 22,305. Neither model chose an exact implementation set without extra files. The deterministic shortlist alone contained all changed sources in 13 of 15 cases. Use these paths to guide inspection. A test import cannot establish which file must change. This measures neither patch correctness nor delivery cost.

Preview with `python3 scripts/sampo_scope_trial.py --imports --model qwen3.5:4b` on the pinned revision. A fresh comparison should use untouched issues and include the cost of applying and verifying a patch.

## File selection on an already planned task

On December 15 at 18:37 UTC, revision 42df90f83e compared the full direct worker instruction with a file-only request. The existing worker discards every field except scope when a brief already has criteria. In a read-only file census, 53 S, 60 M and 19 L planned briefs had criteria and lacked scope. That count includes potentially held work. It cannot tell how often a worker actually paid for discarded fields.

The [recorded trials](local-plan-scope-20261215.jsonl) reuse 13 historical cases with existing tests from the import experiment. Each receives the same short acceptance text and candidate list, including a nearby test and source suggestions. We used native Ollama chat at temperature zero with thinking disabled, 4,096 tokens of context, up to 1,024 output tokens, one model at a time. Arm order alternates. A strict selection must name one to six listed files. A hit requires the existing test and every changed implementation file. Extra counts listed paths outside those targets, summed over valid selections. An invalid reply contributes neither hits nor extras.

|Qwen3.5|Request|Valid /13|Hits /13|Exact /13|Extra|Tokens|Warm seconds|
|---|---|---:|---:|---:|---:|---:|---:|
|4B|Full|0|0|0|0|14,109|35.34|
|4B|Files|13|6|2|15|5,810|2.74|
|9B|Full|12|0|0|4|16,842|75.81|
|9B|Files|13|8|5|9|5,780|3.75|

Both completed trials include a successful control. An earlier 9B attempt stopped on resource pressure immediately after a 120-token control. Including all controls, the measured total was 42,901 tokens. Excluding controls, the shorter request saved 62.6% of tokens but missed its prespecified ceiling on extra paths. That ceiling is particularly restrictive against invalid replies. Keep the result for diagnosis only. No file was edited by a model, no command from a reply was run and no delivery was credited.

## Complete plans with a valid JSON example

At 01d630bb76 the [second paired trial](local-plan-format-20261215.jsonl) compared complete answers to two system instructions. It retained the 13 case descriptions and file lists from the preceding experiment. The original instruction interleaved unquoted instructions and literal fields inside an object. The replacement separated the instructions from a parseable example and omitted the separate verification field that the worker discards. Criteria still require runnable checks.

|Qwen3.5|Prompt|Parsed /13|Structure /13|Files /13|Both /13|Tokens|Warm seconds|
|---|---|---:|---:|---:|---:|---:|---:|
|4B|Original|0|0|0|0|14,109|35.74|
|4B|Example|13|4|2|1|13,512|33.61|
|9B|Original|12|0|0|0|16,842|76.36|
|9B|Example|13|9|5|4|13,872|53.85|

Parsed means Sampo could recover a nonempty JSON object. Structure checks an in-memory normal M brief, including the approach and interpretation rules, a check on each criterion, step coverage, risks and function paths. Files requires valid listed paths and every intended source plus the existing test. Filtering unusable names first gave the same seven file hits and no original hits. These scores measure a subset of plan validation. Semantic correctness, exact application to an active task, build quality, reviewer acceptance and delivery remain unmeasured. The new copying check was tested separately after the trial. No raw replies were retained.

Both models cleared the prior rule of at least one additional structurally acceptable answer without fewer joint or filtered hits. Across the 26 pairs, non-control tokens fell from 30,951 to 27,384 (11.5%). Warm latency p50 fell from 4.297 to 3.242 s and nearest-rank p95 from 6.484 to 4.669 s. The two control calls bring total usage to 58,575 tokens. The minimum observed free VRAM before a measured call was 5,945 MiB. Run the preview at the given revision with `python3 scripts/sampo_plan_trial.py --model qwen3.5:4b --contract`. The native chat transport, fixed short inputs and already studied cases limit generalization. Only the optional local planning instruction qualifies for use on this evidence.

## Helper contracts and accounting, December 15 UTC

The [numeric records](local-helper-contracts-20261215.jsonl) cover four trials on the same installed models. Each started on an idle local server, warmed one model on a correct control, checked headroom before each call and limited output to 512 tokens. e0380567e1 repeats the earlier repair method with one optional correction. b41fc78983 adds `--contract` to scripts/sampo_feedback_eval.py. It gives the signature, task description, all five public examples and format restrictions up front. It omits the broken body and allows no retry. These changes are bundled and the cases were reused. Six further checks per task were held back from prompts and selection. No generated code entered the repo.

|Approach|Model|Calls including control|Tokens including control|Seconds in calls|Hidden passes in order for target, proof, streak, workers|
|---|---|---|---|---|---|
|Repair|4B|3|775|3.494|6, submission rejected, unstarted, unstarted|
|Repair|9B|7|2,566|12.397|4, 2, correction truncated, unstarted|
|Contract|4B|5|1,680|5.471|6, 4, 5, 6|
|Contract|9B|5|1,696|7.783|6, 3, 5, 6|

Read per-call usage once. The tokens field is cumulative. All 20 responses reported usage. The interrupted repair trials spent 3,341 tokens together, including 1,324 on the two unfinished tasks. The original stopped records at 43cd2bf462 have no such accounting. The repeated trials still stop on rejection or truncation. The 4B rejection was inside submission validation or definition, before any public answer could be evaluated. The 9B retry stopped at the output limit. No comparison of completion rates across partial runs is warranted.

Across the complete single-pass trials, every public and hidden check passed for 4 of 8 implementations, or 844 tokens per such result including calibration. Four implementations failed at least one public check and one hidden check. Both models missed the same two stateful helpers. The public suite caught all four incomplete implementations here. With four familiar cases per model there is no estimate of generalization to full patches, superiority to a frontier model, or production cost. Keep completion, ownership and retry bookkeeping in tested code. No routing was changed.

## December 15 · Selecting listed files

The [numeric trial records](local-plan-listed-20261215.jsonl) cover four local trials. For a brief with acceptance already supplied, measure file choice separately from the rest of a plan. Reuse the 13 familiar cases and a pinned local Ollama model. At fedca2544e a shorter file-only prompt on 4B produced zero usable choices for 6,176 tokens. The full planner had two exact choices for 13,512. The 9B trial stopped after its control at the memory limit. A changed digest was refused before inference on a preliminary launch. No limits were relaxed.

At 0d78622013 run python3 scripts/sampo_plan_trial.py --model qwen3.5:4b --constrained and repeat for qwen3.5:9b. The preview reports the pinned inputs and limits. Use the execution switch only with available headroom. The focused arm now limits the output format to the paths presented to the model. An exact choice includes the implementation set and the existing regression module with no other files.

|Model and arm|Usable file lists|Exact of 13|Extra paths|Tokens without control|Minimum sampled free GPU MiB|
|---|---:|---:|---:|---:|---:|
|4B full planner|12|2|7|13,512|8,546|
|4B constrained|13|5|7|6,103|8,546|
|9B full planner|13|5|4|13,872|5,962|
|9B constrained|13|8|6|6,101|5,962|

Across the paired comparison, total model time fell from 86.936 to 6.394 seconds. The p50 and p95 fell from 3.243 and 4.554 seconds to 0.250 and 0.298. Tokens fell from 27,384 to 12,204 (55.4%), or from 3,912 to 939 per exact selection. The constrained arm has a smaller job. It supplies no plan. With control calls the paired trials cost 39,828 tokens. All four trials cost 59,756 tokens.

Each model kept every earlier exact selection in its pair. Extra paths increased on 9B, failing the predeclared criterion. Applying the worker's placeholder check to the new full plan responses left 4 usable plans and 1 joint hit for 4B, 8 usable and 3 joint for 9B. Older numeric records cannot be regraded without raw replies. Do not combine results from the two graders. These trials leave production routing unchanged.

## December 15 · Historical edits

The [96 records](local-repairs-20261215.jsonl) cover four historical bugs, two local models and three ways to assign the same edit. The bugs concern citations, board refreshes, runner lookups and ledger rotation. Each model saw a Sampo request and parent code only. Selecting a location, API or example required separate lead work. Inference timings omit that work, control calls, setup and test time. Every scored run used a 512-token output cap and 4,096-token window, with a single model resident. No solution or generated patch was saved or merged.

|Model|Assignment|Accepted edits of 4|Both checks passed|Tokens|Seconds in calls|
|---|---|---:|---:|---:|---:|
|4B|Plain|2|0|2,505|6.567|
|4B|Related API|3|0|2,486|3.577|
|4B|Exact gap|3|0|2,253|1.157|
|9B|Plain|3|0|2,056|5.837|
|9B|Related API|3|0|2,489|5.341|
|9B|Exact gap|4|1|2,302|2.107|

Only the 9B runner insertion passed both the regression and the neighboring test. These are two checks per task, without a complete review or full project test. The gap assignment shortened model time from 12.404 to 3.264 seconds across the eight tasks compared with plain prompts. It reduced measured tokens from 4,561 to 4,555. The result includes prior knowledge of where the edit belongs and added behavior details. It does not establish autonomous capability, a reliable cost per delivery or parity with a frontier model.

For the table take the plain and guided cases from pair4 and pair9 at 929075430d except runner. Two extra line boundaries shifted the extracted source there. Use runner4 and runner9 at 3b01feb6f4 for that pair. Use gap4 and gap9 at 40f096ee24. The other rows cover an interrupted 4B trial and a memory-pressure stop. Count prompt and output once per call across all eight runs for the total of 23,461 tokens. The tokens column in individual records is cumulative within each run.

At 40f096ee24 preview with python3 scripts/sampo_repair_trial.py --model qwen3.5:4b or qwen3.5:9b. Add --gap for an assigned insertion. Use --calibrate to run the two hidden tests on the parent and reference without a model. For local inference supply --execute with the digest from the matching preview. The script collects all replies before grading. A read-only guest with a private temporary filesystem and no network runs the pinned tests. Calibration requires the intended parent failure and a green neighbor, then both tests passing with the reference applied through the same edit boundary.

## December 15 · CPU intake

Run `sampo exam models --cpu-intake --json` in the Sampo project for the [aggregate measurements](local-intake-20261215.json). The offline classifier shares a normalized sparse vector of hashed words, adjacent pairs and character trigrams. Two logistic heads predict type and tier. A disjoint calibration group selects a temperature for each head by log loss. Each can abstain below 0.8. This diagnostic reads completed task files, uses no inference server and discards weights.

|Split of 2,425 closed requests|Fit|Calibrate|Excluded|Test|Both correct, rules|Majority|Model with rules|Model with majority|Always take model|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Standard ID hash|1,267|284|16|858|191|251|357|333|455|
|Highest task numbers|1,288|272|7|858|155|326|336|377|400|

The splits overlap. Highest task number approximates later intake. Explicit leading type and size tags are removed. Normalized copies of held requests are excluded from both development groups. The first comparison gained 180 correct joint decisions and lost 14. The second gained 193 and lost 12. When both predictions met the confidence threshold, 109 of 121 and 65 of 76 respectively matched both labels. On the second split, type alone scored 440 with rule fallback versus 552 for majority. Changing the fallback to majority scored 599 on type but lowered the first split's joint score. That comparison was added after seeing the initial results.

Closed labels are imperfect. They reflect past process decisions, including defaults. The two heads only concern intake. Accuracy here cannot establish improvement in routing, task completion or code quality. Hold adoption pending independent evaluation and a comparison with Jeff. Existing routing and launch permissions are unchanged.

## December 15 · Corrected insertion prompts

Review of the earlier assignment found two rendering defects. The stub below the new board loop had the indentation of the loop itself. The rotation API declaration ended inside its documentation string. Both problems can mislead a model even though the installed reference change passes. Treat the earlier gap trials as historical measurements of those prompts. At 6443430e89 Python parses each marked code example with a placeholder, and all four reference and parent pairs calibrated.

At 0bb741f369, preview `PYTHONPATH=plugin/lib python3 scripts/sampo_repair_trial.py --model qwen3.5:4b --compact` or substitute qwen3.5:9b. The [complete measurement rows](local-compact-20261215.jsonl) include plan digests, control calls, paired generation costs and independent test results. Inference used a single local model at a time because the server evicts the first when both are loaded. Each model answered both prompts on the same four reused repairs. Answers were frozen before testing. Inputs included the specific insertion site and behavioral constraints authored by the lead. The short form removes historical prose and comments, shows the callable as imported where applicable and summarizes related declarations.

|Model and assignment|Repairs passing both checks|Input tokens|Output tokens|Seconds in calls|
|---|---|---:|---:|---:|
|4B corrected gap|None|2,125|132|1.101|
|4B compact|Ledger rotation|1,145|504|3.142|
|9B corrected gap|Runner|2,125|196|2.176|
|9B compact|Ledger rotation|1,145|173|1.832|

The compact arm used 2,967 total tokens versus 4,578 for the corrected gap, a 35.2% saving on generation including input. Calls took 4.974 seconds versus 3.277 seconds. On 4B the citation reply alone used 440 output tokens. Each arm admitted six syntactically acceptable answers of eight, with one passing repair in the corrected arm and two in the compact arm. The combined 7,937 tokens include both controls. An additional diagnostic replay used 2,450 tokens to inspect the uncorrected 4B prompt behavior. It generated nonexistent APIs for board and rotation.

These four examples are exploratory and reused. Compression lost the 9B runner fix. Keep both modes in the offline evaluation. Neither model qualifies to build or clear work unreviewed. No cloud billing, model configuration change or live task update was part of this comparison.

## December 15 · Source retrieval

At 091c6c5539 run `python3 scripts/sampo_retrieval_eval.py`. For each of 24 known cases take the 120 candidate paths from the adaptive ordering on the repair's parent, before reading the answer. Rank by the request and the file stem plus up to 128 declaration words from that same parent. Score the first correct implementation file, including one case whose source was absent from the list. Count a hit in the top five. MRR averages the reciprocal rank, scoring a missing answer as zero. The CPU vector comparison hashes character trigrams. The final comparison reranks its first 20 by token overlap.

|Method|Mixed hits|Mixed MRR|Source-only hits|Source-only MRR|
|---|---:|---:|---:|---:|
|Current adaptive order|17|0.345|20|0.421|
|BM25|3|0.056|11|0.301|
|Trigrams|1|0.065|11|0.342|
|Fusion|3|0.072|10|0.339|
|Fusion and reranking|0|0.035|13|0.300|

The current order uses recent changes and explicitly named paths. Generic text scores gave up that information. Restricting to implementation paths improved every method. In a separate visibility check with 24 names, the original order retained all reference implementation files and the relevant test for 8 of 24. Taking the first 12 implementation files and first 12 tests raised that to 10, while interleaving same-name tests reached 7. The 120-name list held both for 21. File visibility alone cannot establish better repairs. No ranking was promoted. The CPU replay took 6.93 seconds. No trained embedding model was compared.

The archived prototype performed three vector passes per case. The current replay uses one shared pass, preserves the lexical-only override and rejects mismatched sample sizes. Tests cover matching the exact five-point screening threshold. Check the existing ranking as well as BM25 before any future switch.

## December 16 · Selecting the implementation by number

On 8bf4f83213, preview `python3 scripts/sampo_plan_trial.py --model qwen3.5:4b --owners` and repeat with qwen3.5:9b. Keep the same 13 historical cases and full-planner comparison. From the supplied listing resolve the sole named test module, show only numbered implementation paths and let the model choose up to five. Reject a missing answer, duplicate number, out-of-range index, boolean or unrecognized field. Use `python3 scripts/sampo_plan_trial.py --imports-only` on 17a5dbc556 for the deterministic control. It ranks the same visible paths by references on the parent revision. The method row uses the production planner's existing preference for a unique named test method.

|Selection|Includes all needed /13|Exact /13|Extra files|Tokens|Warm seconds|
|---|---:|---:|---:|---:|---:|
|4B full|2|2|7|13,512|33.020|
|4B numbered|9|9|3|5,040|1.391|
|9B full|5|5|4|13,872|55.855|
|9B numbered|9|3|10|5,055|2.276|
|Module imports|9|9|3|0|unmeasured|
|Method imports|10|10|2|0|unmeasured|

[Measurements](local-plan-owners-20261216.jsonl) include both previews, calls, the aborted 9B load attempt and both import baselines. Warm times are accumulated HTTP time after calibration. The two complete trials used 18,672 and 19,047 tokens with controls. A third 120-token control before the pressure stop brings the total to 37,839. Free GPU memory sampled before warm requests stayed at or above 10,601 MiB with 4B and 8,127 MiB with 9B. The 9B owner selection preserved prior hits but failed the ceiling on unrelated files. The two models spent 63.1% fewer tokens on the smaller job. Sampo's existing test-method lookup found the most exact sets. It missed the two-source receipt change, the runner and a trial whose implementation was outside the menu. These are repeated, adapted tasks with known nearby tests. Keep the rule as a hint. The measured file set is neither proof of a valid plan nor proof that a patch works.

## December 16 · Test imports in nested packages

Run `python3 scripts/sampo_plan_trial.py --import-history` at 16e746e93f and b791401932. The script selects up to 120 non-merge commits in each group, newest first from 1d14bdcfe8 back to November 25 at 00:00 UTC. Require exactly one matching Python source in plugin/lib/sampo and one Python test in plugin/tests in the change. The source answer is used to select and grade the sample. Ranking uses only the test name and the parent tree. Other nonmatching files may also have changed.

Of 116 nested changes, 17 created a source or test absent on the parent. This left 99 observations representing 23 distinct file pairs and 22 distinct sources. Among the first 120 top-level changes, three lacked a parent file. The remaining 117 observations represent 59 pairs and 37 sources. These are repeated, retrospective cases. They cannot estimate performance on unrelated tasks.

|Changed implementation suggested from test module|Before|After|
|---|---:|---:|
|Nested cases with any suggestion|33/99|99/99|
|Nested, first choice|0/99|83/99|
|Nested, first two|0/99|96/99|
|Top-level, first choice|95/117|95/117|
|Top-level, first two|103/117|103/117|

The combined first-two rate rose from 103/216 (47.7%) to 199/216 (92.1%). Import ranking cost zero model tokens. The regression includes a named method, aliases from nested modules and a changed working copy that differs from committed source. A candidate must be tracked and pass the credential filter. The planner does not grant edit scope.

A separate experiment moved an exact filename match to the front. That recovered nine first choices but displaced three correct files, all for event changes accompanied by API tests. It added no second-choice coverage. Leave the filename rule unchanged. No model wrote code in this experiment, which measures file hints only.

## December 16 UTC · Constrained insertions and wider checks

**The 9B model passed three of four repairs under the wider gate.** One additional apparent success failed a neighboring check. The [measurements](local-typed-20261216.jsonl) contain calls, token counts and outcomes only. No model code was installed in Sampo.

At a920cad87c run `python3 scripts/sampo_repair_trial.py --model qwen3.5:9b --typed` to preview the original protocol. A future rerun at 7caee5b0a9 includes the stronger grader. Use `--calibrate` first. Use `--execute` with that revision's preview digest only on an idle local server. The two arms alternate order, share a pinned parent, task, API hints, edit location and hidden methods. Typed adds a schema and a short instruction for a single expression or block. All answers are fixed before testing. Guest tests have no network, credentials, writable source or access to the live project. Initial setup and control calls are excluded from arm totals.

|Weights and method|Original two tests per repair|Wider score|Warm tokens|Warm model seconds|
|---|---:|---:|---:|---:|
|4B compact|1/4|Unmeasured|1,649|3.095|
|4B typed|1/4|Unmeasured|1,343|1.231|
|9B compact, repeat|1/4|1/4|1,318|1.766|
|9B typed, repeat|4/4|3/4|1,436|2.460|

The first completed 9B pass had identical narrow scores and token counts at 1.777 and 2.479 seconds. An earlier attempt stopped at the resource gate after 195 control tokens. The two completed passes used 2,949 tokens each including the control. The 4B format comparison used 3,189. A separate 4,103-token 4B prompt trial went from zero of four to one of four by shortening the input. Removing a spurious Python statement wrapper by hand helped one answer in that diagnostic. That edit received no credit.

I checked the repeat's frozen candidates against the rest of each historical test class. The unsplit board class timed out even on the reference. I kept the sandbox limits and ran two methods per guest, repeating the adjacent check for an odd remainder. The pinned fixes passed all methods. The grader rejects missing, skipped, errored and failed checks and requires the original parent to fail its intended test. It only expands candidates that pass the initial pair. There are 6 declared methods for citations, 33 for board scheduling, 6 for the runner and 3 for ledger rotation. The typed citations repair failed one of six methods. Typed board, runner and rotation passed. Plain text passed rotation alone.

At the stronger gate, 9B used 9% more total warm tokens and 39% more warm model time with structured output. Tokens per passing repair fell from 1,318 to 479, down 64%. The narrow gate alone would suggest 359. The denominator is four reused examples with supplied edit boundaries. It excludes retrieval, review, test runtime, other agent costs and failed starts. No inference calls were added for the wider checks. A fresh set of complete tasks with independent review is needed before routing changes.

## December 16 UTC · Does a local second opinion pay for itself?

The [160 decisions](local-council-20261216.csv) compare plan reviews on the installed Qwen3.5 4B and 9B Q4_K_M models. Each reviewed the same 16 proposals per set. Each requirement had one matching plan and one flawed plan. The other model responded only on an objection and the reviewer could reconsider once. Only the requirement and proposal were supplied, without labels. This exercises `council.check` through Ollama on loopback with temperature zero, thinking off, 4,096 context and 240 output tokens. These tests measure static review, not implementation skill. They contain no external reference grade or user work.

|Set and instruction|Valid first replies|Correct first votes|Correct final decisions|Flawed plans accepted|Sound plans rejected|Calls|Tokens|Total inference time|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Development, original|31/32|22|21|9/16|2/16|43|9,032|21.61 s|
|Development, try to disprove|27/32|15|16|1/16|15/16|58|16,804|36.97 s|
|Development, balanced|32/32|23|26|1/16|5/16|60|14,105|26.32 s|
|Held, original|32/32|20|20|9/16|3/16|45|9,251|21.10 s|
|Held, balanced|31/32|23|25|2/16|5/16|57|13,396|28.48 s|

The original instruction included an example affirmative vote. The skeptical instruction overcorrected. I chose the balanced prompt after the first set, then alternated the order of original and balanced per model and case on eight separate pairs. The balanced prompt asks for a concrete comparison and a reason, with no example vote. An invalid initial reply receives no first-vote credit. At the end an unapproved plan goes back for revision. On the second set accuracy rose from 62.5% to 78.1%. The 4B reviewer improved from 10 to 13 correct and the 9B reviewer from 10 to 12. False approvals fell from nine to two and false objections rose from three to five. The sample is small and the two judgments on one plan are correlated.

**Cost matters.** On the held set, moving from original to balanced review cost 44.8% more tokens and 35.0% more inference time. Median and nearest-rank p95 latency over a complete decision went from 484 / 1,754 ms to 831 / 2,213 ms. Balanced first votes alone cost 6,426 tokens, 426 / 729 ms and accepted two bad proposals. The extra turns cost 6,970 more tokens for two additional correct decisions and prevented no further false approvals in this sample. A single vote cannot prove a change correct. Keep independent verification, use the cheaper single-profile route for routine work, and use `--no-council` to avoid extra reviews on paired runs. No live profiles or defaults were promoted.

I excluded controls, admission pauses, cooling and reloads from the table. The first two loads took 3.65 and 5.81 s. Both models remained on the 16,303 MiB GPU together with about 3,835 MiB free. Available host RAM fell from about 21 GiB to 7,820 MiB during the sustained comparison. At 08:48 UTC their two processes showed 6,580,596 and 6,711,992 KiB anonymous RSS. Both expired without a forced unload and available RAM recovered to 19,405 MiB. This distinguishes VRAM fit from safe sustained host capacity. It does not establish a leak. The pressure gate paused once after loading, then stopped the follow-up after 61 decisions. I repeated the controls after expiry and completed only the last three positions. No profiles were changed and no other model was unloaded.

Run `python3 scripts/sampo_council_eval.py --held` to preview. Add `--execute` to run the installed policy on an idle server when headroom allows. Omit `--held` for the development set. The script imports the current council prompt. The original instruction is in 98974e67f0. Controls are excluded from the saved decision table. `test_sampo_council_eval` recounts matched outcomes, failures and token totals.

## December 16 UTC · Inbox triage on the installed GPU

At 73aaf31bda and 20edadd77d, T-14530 shares a call across up to four overdue asks with independent task IDs, options, validation and keyed replies. Model suggestions stay advisory. A first list-shaped response prototype dropped 4B development accuracy from 12/16 to 5/16. It was reverted. The revised prompt supplies an exact-title hint. It reached 16/16 on both development sets. Use the independent cases below for comparison.

[Cases and per-call measurements](local-inbox-20261216.json) use 16 synthetic requests, four exact matches, four paraphrases and eight close negatives. Each request has three options. Each model saw each case both ways. The original sends one request at a time with ASK_PROMPT from 1d24282513. The revised prompt uses backlog._ask_groups and _ask_verdicts. Alternate first method by group and model, starting with single on 4B and shared on 9B. The ids field lists wrong or missing replies. Reproduce with the pinned digests in scripts/sampo_lead_eval.py, the local loopback Ollama server, warm control, temperature zero, 4096 context, 300 output, thinking off, one-minute keepalive. Count prompt and generated tokens. Stop on host pressure. The 9B run waited for headroom.

|Qwen3.5|Calls|Correct|Valid replies|Tokens|Wall seconds|
|---|---:|---:|---:|---:|---:|
|4B single|16|9|15|5,001|4.943|
|4B shared|4|13|16|2,032|1.496|
|9B single|16|15|16|4,990|7.138|
|9B shared|4|15|16|2,044|2.335|

Across both models the score rose from 24 to 28 of 32, tokens fell 59.2% and wall time fell 68.3%. Four paraphrases were still missed. Production grouping limits options to three instead of twelve, a recall tradeoff this fixed-option experiment cannot measure. Forty older Sampo requests with simulated answers required 10 calls instead of 40, 15,405 prompt characters instead of 42,421 and a peak of 2,160 instead of 2,329. No real requests went to the model. Neither experiment establishes coding ability, frontier parity or cost per delivered task.
