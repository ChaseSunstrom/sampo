# Measuring local coding and classification

## Real issues in public projects: close to the published cloud models

**Qwen 4 35B on a server its user owns solved 41 of 68 real issues, 60.3%.** The best published result on the same 68 tasks is 64.7%, for Claude Opus 4.8 in Claude Code; Claude Opus 5 with a simple worker reaches 63.5%. The tasks are the [SWE-rebench leaderboard](https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard)'s Python issues of spring 2026 that were set aside for this and never used to build the worker, which was frozen before it saw the first of them.

| On the same 68 tasks | Worker | Solved | Runs a task |
|---|---|---:|---:|
| Claude Opus 4.8, extra-high effort | Claude Code | 64.7% | 2 |
| GPT-5.5, extra-high effort | simple | 64.1% | 5 |
| Claude Opus 5 | simple | 63.5% | 5 |
| GPT-5.5, medium effort | simple | 60.6% | 5 |
| **Qwen 4 35B** | **Sampo's** | **60.3%** | 1 |
| GPT-5.4, medium effort | simple | 56.2% | 5 |
| Claude Opus 4.8 | simple | 55.4% | 10 |
| Claude Sonnet 4.6 | simple | 51.5% | 5 |

A task counts when the project's hidden tests for the issue pass and none of its other tests breaks. One attempt had 50 minutes, no network and no cloud model. The middle run took 41 minutes, 5.2 million tokens read and 69,000 written. [Every task's result](../bench/smith_swe_results.json) and [the runner](../bench/smith_swe.py) are in the repository.

What to keep in mind:

- With one run of 68 tasks the score could be 12 points higher or lower by chance. It says "about as good", not "as good" or "better".
- The worker matters as much as the model: Claude Opus 4.8 goes from 55.4% to 64.7% in Claude Code. Ours has a fresh context try each change before it is handed in; most rows above have a simple one with the same few tools.
- The model may have seen these public repositories, and perhaps the fixes, in training. So may the others.
- Newer models than the ones above, Claude Opus 5.6 among them, have no published result on these tasks.
- Eight of the 76 tasks are left out. The project's own fix fails their tests here, for several of them because they need the internet. One of the 68 was run three times: the first run was cut when memory ran out, the second one's answer was lost by a fault in the runner, and the third counts. It failed.

Of the 27 misses, 12 ran out of time, 2 lost the server and 1 used up its turns. Six runs never wrote a change: five looked for 50 minutes, and one ran out of turns after 14 minutes. Three runs made one call 78 to 414 times. The next worker takes a model out of such a circle and tells it when nothing is written yet. We ran five of those misses again with it: all five wrote a change this time and two were solved. That shows the fault is gone, not a better score, because only misses were tried again; tasks nobody has run yet will measure it. All five used up their 50 minutes. One also showed a new fault: the project's subject is tool calls, and each time the model wrote such a tag into a file, the model server cut its text there. The worker now explains that and lets it write the tag.

### February's issues: 36 of 53, with more time

**The repaired worker solved 36 of 53 issues from February 2026, 67.9%.** Nobody had run them here before, and each run was one attempt of 90 minutes instead of 50. The middle run took 38 minutes, 6.8 million tokens read and 69,900 written. [Every task's result](../bench/smith_swe_february_results.json).

- The data set lists one of these issues twice, under the project's old owner and its new one. Both runs solved it. It is counted once here, and the results file keeps both rows.
- This is no gain of eight points over spring's 60.3%. The tasks, the worker and the time all changed. Nine of the 36 were solved after more than 50 minutes, so spring's limit would have cut them.
- We found no published result of another model for these tasks, so there is none beside it. By chance alone the score could be 13 points higher or lower.
- The two repairs held: every run wrote a change, and only 2 of 53 ran out of time, one of them with its issue solved. Of the 17 misses, 10 fixed none of the hidden tests and 5 fixed some. One fixed 41 of 44. One fixed all 3 and broke four tests that had passed.
- Three more tasks are left out, because the project's own fix fails their tests here. One attempt was cut by a machine stop and started again from nothing. Eight others began without access to the model server and made no call; those tasks were then run once.

## A local model that solved every unseen task

**A 35B model on a server its user owns completed 12 of 12 coding tasks it had never seen**, in one run each, with no example and no cloud model. Inside a run the worker may try again: the twelve took 17 code replies. The tasks were [frozen beforehand](local-transfer.md), the worker was frozen before it saw them, and all twelve answers were saved before any was graded.

| Run | Tasks | Passed | Wrong answers accepted | Output tokens | Typical time |
|---|---|---:|---:|---:|---:|
| Development, first worker | 14 cases of 11 tasks | 14/14 | 0 | 513,913 | 12 min |
| Development, frozen worker | the same 14 | 14/14 | 0 | 269,869 | 6.3 min |
| **Unseen, frozen worker** | 12 tasks in 3 packages | **12/12** | 0 | 315,835 | 7.9 min |

Passing means the old tests, the held-out tests and any example all pass. The per-case scores are in [the results file](../bench/smith_native_results.json).

### What this does and does not show

- These are small packages, three to five modules of Python and at most 83 KB, with one change each. Large projects, other languages and long tasks are not measured yet.
- Twelve tasks and one attempt each is a small sample. It cannot tell a worker that always succeeds from one that fails one time in five.
- The 11 development tasks shaped the worker, so only the twelve unseen ones test it. They are spent now: a later version needs new ones.
- [A second agent's audit](local-transfer.md) rebuilt all twelve answers from the saved replies and graded them again: 12 of 12, with no sign of a leaked test. It also found what the held-out tests had missed: two of the answers refuse a rarely used kind of Python iterable that the reference solutions accept.
- The model's own tests are the weak part. On the unseen tasks, 6 of the 12 test files also refuse the reference solution somewhere, so the step that weighs a failing test against the request is needed. Tests and that step used 62% of all tokens.
- It is a separate [worker script](../bench/smith_native.py). Smith does not use it yet, and local routing stays off.

### What made the difference

1. **Reading what the model writes.** Local models put changes in several patch styles and misplace blank lines. The reader accepts each as meant and refuses a change it cannot place, with the reason. On the same saved replies this took GPT-OSS 20B from 4 to 6 of 8 tasks, and later to 7.
2. **Tests written from the request.** Before it accepts an answer, the worker has the model write tests from the request alone, in a conversation that never saw the answer. A failing test is weighed against the request's words before it may ask for a repair.
3. **Another try with the reason in view.** A refused patch does not hide the test that still fails, two refusals ask for whole files, and a start that leads nowhere is begun again.

The model's tests are worth their cost. We broke 11 accepted answers in 171 places: 59 of the broken copies still passed the visible tests, and the model's own tests refused 58 of them. One test file did as well as two, so the frozen worker writes one ([the experiment](../bench/smith_gate.py)).

A 20B model on one consumer graphics card, with an earlier version of the same worker, passed the four development cases it reached before its time was up, two different tasks.

## Earlier results from the same day

**One attempt out of six passed every check with a local repair model.** It migrated the alignment API and its callers with a visible example. All three request-only attempts at that migration failed. The example tested the difference between the new constants and old string arguments. Neither interval arithmetic nor wrapping passed.

On eight other requests, GPT-OSS 20B completed **7/8 on replay and 5/8 on fresh replies** with the experimental patch reader and hand-written checks. It scored **0/6** on the original set with both draws. These are different tasks on one small package. See [the reader comparison](#when-is-a-second-model-worth-trying) and [the separate cross-package test](local-transfer.md).

The [original Smith runs](../bench/smith_tasks.json) used a planner and file tools. The [compact experiment](../bench/smith_compact_results.json) repeated the same six combinations of request, help, model weights and independent tests with a separate worker that submits whole files. The repair experiment added Qwen 9B. No offline run changes Smith’s live routing.

| Six attempts across three tasks | Passed | Visible passes that failed independent checks | Calls | Input + output tokens |
|---|---:|---:|---:|---:|
| Original Smith runs, December 26 | 0/6 | 1 | 288 | 3,538,767 |
| Smith with updated worker and deadline, December 27 | 0/6 | 1 | 257 | 3,255,198 |
| Compact worker, up to four replies | 0/6 | 0 | 24 | 143,484 |
| First reply plus Qwen 9B repair | 1/6 | 2 | 16 | 105,971 |

The regular Smith rerun used 8.0% fewer tokens than the original and still passed zero tasks. The compact worker used 95.9% fewer tokens than the original and rejected 15 of 24 replies for format, truncation or no change. Reducing calls alone left every task unsolved. Repair used 33,990 tokens for the reused first replies and 71,981 for new replies, taking 459 seconds across the six attempts including the original replies. Two repairs passed the visible suite while breaking compatibility. The compact and repair rows overlap, so adding their costs would double count work.

### What changed in the regular Smith rerun?

The `planner` section of the [saved scores](../bench/smith_compact_results.json) records the six full runs at `94d51cccd3`. They took 955 seconds in total, including verification. The same models and request modes ran in the original order, with a 350-second worker deadline inside the 360-second external limit. The measured code remained fixed for all six attempts.

- All three request-only alignment runs stopped before editing. In the first, the planner supplied two new checks when Smith requested one. Smith rejected the pair. The other two plans each named a change without a file path.
- The alignment and wrapping attempts with examples used 72 model calls each. The model repeatedly rewrote code and still broke the regression tests. Smith stopped with 52 and 13 seconds left respectively and recorded why it declined another extension.
- Interval arithmetic passed the public examples and Smith closed the task. The hidden tests failed again. A clean close on the public tests remains insufficient evidence of completion.

A subsequent planner change keeps extra, distinct checks within the existing limit, asks one targeted question about a missing path and handles code formatting in numbered interpretations. Smith checks returned paths against tracked files. It still validates the complete plan. Those changes came **after** these six attempts.

I replayed the three rejected drafts separately. The first Qwen draft passed structural validation with both extra checks retained. The last Qwen draft passed after the model supplied tracked paths. MiMo still gave no usable list. The two path questions used the request, file list and recorded steps, without the earlier conversation. I tried both a 160-token output limit and Smith’s 8,192-token limit. MiMo hit the first limit and returned prose at the second. Together the four calls used 2,240 tokens. These checks establish whether a draft gets through plan validation. They do not establish whether its commands are correct or its implementation would pass.

### What Smith could read from the saved replies

**Eleven of 15 failed file actions omitted the file contents.** The [action audit](../bench/smith_edit_results.json) covers the three original runs with surviving action logs, three reproductions and all six reruns. These are repeated attempts on the same project. A successful file action means the tool accepted a change. It says nothing about whether the result was correct.

| Saved Smith runs | Writes | Missing content | Edits | Old text unmatched |
|---|---:|---:|---:|---:|
| Three originals | 21 | 2 | 29 | 2 |
| Three reproductions | 11 | 4 | 9 | 0 |
| Six reruns | 39 | 5 | 34 | 2 |
| Total | 71 | 11 | 72 | 4 |

The missing field affected 15.5% of writes and 7.7% of all file actions. Six malformed writes had multiple lines of source in the filename. Smith now asks for the path and contents together before touching any file. It keeps multiline targets out of the activity feed. When the old text in an edit no longer matches, Smith asks the model to read the current file again.

The logs keep a bounded filename and an action key. Six of the 11 reconstructed calls matched their original keys. Five filenames ended at the 200-character logging limit, so those replays cover only the missing-field error. The four failed edits lack their old and new text. **No missing source was reconstructed, and no failed Smith task is counted as recovered.**

When only whitespace differs, a native edit can use a unique line match. Smith used to remove the indentation before a statement and leave the old newline behind even when the replacement included its own. Preview and execution now share the corrected boundaries. If a requested line break is missing or multiple places match, Smith cannot use that fallback. The [regression tests](../plugin/tests/test_smith_edit_replay.py) include an edit that goes through the normal task close and byte checks with both LF and CRLF.

#### Separate replay of GPT-OSS first replies

The [offline reader test](../bench/smith_edit_replay.py) also takes the first GPT-OSS reply to each of 28 whole-file worker prompts. Smith at `70fc1d9509` extracted zero edits from these replies. The test checks the original prompts, passes each reply through Smith’s updated local reader and grades any resulting module in the isolated Ledger test environment. One reply hit the output limit. The reader rejected eight more and parsed 19. Twelve passed all checks.

| Recorded draw | Cases | Parsed | Passed visible checks | Passed all checks |
|---|---|---:|---:|---:|
| Temperature 0 | Original six attempts | 1/6 | 0/6 | 0/6 |
| Temperature 0.35 | Original six attempts | 2/6 | 1/6 | 0/6 |
| Temperature 0 | Eight additional requests | 8/8 | 8/8 | 7/8 |
| Temperature 0.35 | Eight additional requests | 8/8 | 6/8 | 5/8 |

Across the two draws on the original six attempts, six proposals had multiple file sections and two lacked a unique match for the original lines. One was cut off. Of the three that parsed, only one passed the visible suite and it failed independent tests. Applying a partial migration could leave callers broken, so Smith asks for one file at a time.

On the additional requests, both lexer answers passed public checks and failed independent tests. The second draw also failed public checks for grouping and prices. These replies were used to develop the reader. Their scores measure how well it handles known formats. Fresh end-to-end Smith runs are still needed to measure any change in task completion.

Smith prefers native tools. On a writable local turn it can also read a complete, single-file patch. Changes must match the existing file in order and at a unique location. The reader handles empty outer context and a consistent space after diff signs. For a whole Python module it can accept surplus blank lines at existing separators after top-level statements. It checks the original syntax tree so this rule cannot discard blank lines inside strings. An addition must create a new file. The normal edit and write guards still apply. The reader makes no model call and changes no routing setting.

With the private evidence directory containing `original`, `control`, `planner`, `oss` and `resample`, regenerate the public counts on a disposable Linux checkout with Landlock. This command runs previously generated candidate code. It makes no inference requests.

```sh
PYTHONPATH=plugin/lib python3 bench/smith_edit_replay.py --evidence "$EVIDENCE" |
  diff -u bench/smith_edit_results.json -
```

### Eight additional requests

The [task list](../bench/smith_holdout.py) was fixed before running either compact worker on these requests. Each model saw the original package and request, without an example. The later parser, single-call and fallback comparisons reuse these tasks and are exploratory. Every score includes failures.

| Worker or replay | Passed | Visible passes that failed independent checks | Calls | Tokens | Tokens per pass |
|---|---:|---:|---:|---:|---:|
| Qwen 4B, compact | 1/8 | 2 | 28 | 136,941 | 136,941 |
| MiMo 9B, compact | 0/8 | 0 | 32 | 169,148 | — |
| Qwen 4B, first reply replayed | 2/8 | 2 | 8 | 33,920 | 16,960 |
| MiMo 9B, first reply replayed | 2/8 | 0 | 8 | 40,858 | 20,429 |
| Qwen 9B, one fresh reply | 1/8 | 2 | 8 | 35,848 | 35,848 |

- Qwen 4B completed customer names. Reading complete modules in additional formats recovered its first answer for tax rounding.
- The strict reader rejected all 32 MiMo replies. The revised reader recovered passing first answers for customer names and unique invoice numbers.
- Qwen 9B completed customer names. Its numbering and lexer edits passed regressions but failed the independent tests.
- Neither Qwen size nor MiMo solved grouping, filenames, prices, INI parsing or lexing in this comparison.

The Qwen 4B compact runs show why the independent tests matter. The numbering edit passed visible tests but returned only 1,915 distinct invoice numbers in a recorded sample of 3,000. The exact count can vary. The lexer passed regressions but failed on escaped characters. The prices edit rejected a valid ungrouped price and converted a single fractional digit to the wrong number of cents.

The replay also tested all six orders for trying one different model after a format or regression failure. The choice used only the visible outcome. MiMo followed by Qwen 4B would have completed three requests for 68,228 tokens across 14 calls, with one false visible pass. The opposite order would have completed two for 53,799 tokens across 12 calls. Qwen 4B alone had the lowest token cost per success among these three smaller models. These are estimates from existing generations. They omit model switching and need fresh tasks before they can support a routing decision.

The JSON file keeps scores for full attempts and first replies in matching task order, plus all six fallback summaries. `terminal` describes the worker’s own outcome. Only `passed` includes every independent check. Time covers model work and any checks in the worker loop. A first-reply time ends at the reply. Independent grading time is excluded.

### Testing larger models

GPT-OSS 20B and Gemma 4 12B each used the six fixed attempts and eight additional requests. Every case started from the original package. The worker allowed one revision within 360 seconds. If an example passed alongside the regressions, the worker stopped. With only regressions it requested a review, keeping a previously passing version if the review broke it. The worker relayed only public check output.

The local settings were a 16,384-token context, 4,096 output tokens per call, seed 42 and temperature zero. GPT-OSS used low reasoning and Gemma used thinking off. This comparison changed the context and call budget as well as the models. The original six include repeated requests, which can produce identical answers at temperature zero.

GPT-OSS frequently returned patches despite the whole-file instructions. The patch replay uses only the first reply. It accepts changes where the context and removed lines match the original file exactly once, in order. Each new file must consist entirely of additions. The entire proposal must pass the file and size restrictions. The model has no shell tools. A separate grader executes proposed Python in the same isolated environment.

To test the reader on new answers, a second run drew one new GPT-OSS reply at temperature 0.35 for every case, using the same prompts and no prior answers. The two-draw comparison charges both generations even on failures. It takes the first when the public checks pass and the second otherwise. Only the public result affects selection. This is a comparison on previously seen tasks. It does not predict the success rate on new projects.

### Checking the request before accepting an answer

Examples and regression tests can leave parts of a request untested. I wrote [additional public checks](../bench/smith_probes.py) for ten requests, using rules such as reflected arithmetic on exact fractions, escape sequences and caller locations for deprecation warnings. The customer-list request specifies no method name or return type, so it keeps the original tests. The checks don't read hidden results. Each of the ten rejects the starting package and accepts the reference change.

These checks were designed after looking at earlier failures. I replayed the publicly accepted Qwen repair candidates, the first replies from the two smaller compact workers on the eight additional requests, the single Qwen 9B replies and the first GPT-OSS replies with patch support. Across 17 public passes, the checks rejected all seven that failed independent grading. They retained the six correct answers they covered. The four other correct answers were customer lists. The result supports checking more of a request before accepting it. It does not establish the accuracy of automatically generated checks.

The final replay uses the same two GPT-OSS draws and their full cost. It takes the first answer passing the public suite and the extra checks, then the second if needed. If neither passes it abstains, which counts as a failure. The checks can change which answer wins or prevent a false pass. They never change the required independent tests.

The [larger-model scores](../bench/smith_large_results.json) include each individual attempt. Tables with overlapping replies cannot be added together.

| Original six attempts | Passed | False visible passes | Calls | Tokens | Tokens per pass |
|---|---:|---:|---:|---:|---:|
| GPT-OSS 20B, up to two replies | 0/6 | 0 | 12 | 56,571 | — |
| GPT-OSS 20B, first reply | 0/6 | 0 | 6 | 27,732 | — |
| GPT-OSS 20B, first reply with patches | 0/6 | 0 | 6 | 27,732 | — |
| Gemma 4 12B, up to two replies | 0/6 | 0 | 12 | 78,532 | — |
| Gemma 4 12B, first reply | 0/6 | 0 | 6 | 37,074 | — |
| Gemma 4 12B, first reply with patches | 0/6 | 0 | 6 | 37,074 | — |
| GPT-OSS, fresh 0.35 draw with patches | 0/6 | 0 | 6 | 27,258 | — |
| GPT-OSS, two draws | 0/6 | 0 | 12 | 54,990 | — |
| GPT-OSS, two draws with extra checks | 0/6 | 0 | 12 | 54,990 | — |

| Eight additional requests | Passed | False visible passes | Calls | Tokens | Tokens per pass |
|---|---:|---:|---:|---:|---:|
| GPT-OSS 20B, up to two replies | 1/8 | 1 | 16 | 68,065 | 68,065 |
| GPT-OSS 20B, first reply | 1/8 | 1 | 8 | 30,005 | 30,005 |
| GPT-OSS 20B, first reply with patches | 4/8 | 1 | 8 | 30,005 | 7,501 |
| Gemma 4 12B, up to two replies | 0/8 | 0 | 16 | 73,082 | — |
| Gemma 4 12B, first reply | 0/8 | 0 | 8 | 34,442 | — |
| Gemma 4 12B, first reply with patches | 0/8 | 0 | 8 | 34,442 | — |
| GPT-OSS, fresh 0.35 draw with patches | 4/8 | 1 | 8 | 29,091 | 7,273 |
| GPT-OSS, two draws | 4/8 | 1 | 16 | 59,096 | 14,774 |
| GPT-OSS, two draws with extra checks | 4/8 | 0 | 16 | 59,096 | 14,774 |

On the extra eight tasks, the exact patch reader recovered filenames, customer names and tax rounding alongside INI parsing. A fresh GPT-OSS draw passed those same four tasks. Combining the two draws gained no additional passes. The extra checks prevented a false acceptance of the lexer in both draws.

Gemma completed all 28 calls across the 14 attempts and passed none. Those attempts used 151,614 tokens and 382 seconds. The corresponding GPT-OSS attempts used 124,636 tokens and 336 seconds. The fresh GPT-OSS generation alone took 123 seconds across 14 calls. These are active times under varying load. Model loading is included, while waiting for access to the GPU between cases is excluded.

### When is a second model worth trying?

The [fallback replay](../bench/smith_cascade.py) used the same additional requests and public checks. A second model contributes its first reply only if the first model's answer fails to parse or fails a public check. A hidden failure cannot trigger a retry. All six model orders were evaluated twice, with two different ways to interpret the GPT-OSS reply.

| First model → backup | GPT-OSS reader | Passed | Calls | Tokens | Tokens per pass |
|---|---|---:|---:|---:|---:|
| GPT-OSS → MiMo | Exact context | 5/8 | 12 | 49,428 | 9,886 |
| MiMo → GPT-OSS | Exact context | 5/8 | 14 | 64,626 | 12,925 |
| GPT-OSS alone | Experimental native | 7/8 | 8 | 30,005 | 4,286 |
| GPT-OSS → MiMo | Experimental native | 7/8 | 9 | 37,067 | 5,295 |
| MiMo → GPT-OSS | Experimental native | 7/8 | 14 | 64,626 | 9,232 |

The native reader from `be56edfcd5` recovered grouping, numbering and prices. It treats a final `*** End of File ***` marker as the end of a patch. An earlier revision inserted that marker into a Python module and lost a correct answer. The lexer reply passed regressions but failed the extra public checks. No backup solved it. The native reader also scored 0/6 on the first set. It was developed after seeing earlier outputs. The totals estimate costs from the first replies already recorded, excluding switching time. These are exploratory results, with no change to live routing.

The same native reader applied to the **fresh** GPT-OSS replies yielded **5/8** for 29,091 tokens (5,818 per verified result). Those passes were numbering, filenames, names, INI parsing and tax rounding. Across both sets, the extra public checks rejected two alignment answers, a wrapping answer and a lexer answer that passed the ordinary visible suite. All four failed independent grading. The comparison uses the same requests as before. It provides a second generation, without an independent task sample.

## Can a model finish the whole change?

Use a disposable Linux checkout with Landlock and the local Ollama service. The public Ledger package is small enough to fit in one context. The [six historical attempts](../bench/smith_tasks.json) cover three requests, with repeated runs and two model sizes. The interrupted run is recorded separately. Run the grader controls before model evaluation.

```sh
export PYTHONPATH=plugin/lib
python3 -B bench/smith_compact.py --suite six --self-test
python3 -B bench/smith_compact.py --suite holdout --model qwen3.5-4b-32k:latest --self-test
```

The controls require the starting package to fail hidden checks and the reference implementation to pass. The wrap regression tests already account for the new indentation and long-word rules. Four of the eight extra tasks also change earlier behavior. They use updated public expectations from the spec suite. Each starts from its own clean snapshot, so the tax task keeps the original ungrouped invoice layout. The contradictory case in the queue needs an impossibility judgment and is excluded from the executable comparison.

### Collect comparable attempts

Use fresh private directories for each command. The scripts refuse model work when local inference is disabled. For a separately authorized offline evaluation, add `--allow-local-eval` to that invocation. This leaves the normal setting alone.

```sh
python3 -B bench/smith_tasks.py --mode example --task interval \
  --model qwen3.5-4b-32k:latest --evidence "$HOME/smith-control"
python3 -B bench/smith_compact.py --suite six --evidence "$HOME/smith-six"
python3 -B bench/smith_compact.py --suite holdout --model qwen3.5-4b-32k:latest \
  --evidence "$HOME/smith-holdout"
```

The first command exercises the regular Smith planner and tools, with a supplied verifier for example mode. Its score also requires a clean Smith close. Use `--mode request` to leave planning to the model. Retain the event log and standard error to separate plan rejection, tool failures, repeated edits, timeouts and false completion. The December 26 runs and the three reproductions had only a 360-second external limit. New Smith controls tell the worker to finish within 350 seconds. The external limit stays at 360 seconds to allow for startup, cleanup and a final event.

To repeat the six normal Smith runs, repeat the first command once for each entry in `pilot_runs` followed by `runs` in [the original record](../bench/smith_tasks.json). Use each entry’s mode, model and task with a unique evidence directory. The worker deadline applies to these runs. The `planner` rows record the December 27 attempt order and the grade from each private evidence folder.

The next two commands run a separate offline coding experiment. A local model receives the entire small package, the request and any visible example. It returns complete changed modules. The harness rejects partial replies, duplicate paths, writes outside the package and unchanged submissions. It runs the fixed visible suite on each valid candidate, then feeds back the current source and the latest failure. If the first edit passes, one review can improve it. A later broken edit cannot replace a passing snapshot. Each attempt allows four model calls within 360 seconds. Each call has a 32,768-token context and a 4,096-token output cap. The model has no shell or file tools.

The selected snapshot is graded independently in a fresh read-only tree. Every required check must pass, including the hidden suite. The hidden results arrive only after model work ends. The private evidence directory contains prompts, answers, candidate source, grader output and aggregate scores. Keep it out of version control. The experiment does not submit a patch to a live project or close a real task.

### Interpreting results

For each model, count successful attempts, failures, input and output tokens, time and visible passes that failed independent grading. Divide the tokens from **all** attempts by successful attempts to estimate tokens per verified result. With no success, that ratio is undefined. Different tokenizers, cached prompts and other work on the machine affect the comparison. The test does not price electricity or compare a paid model. A result on this small Python package cannot establish performance on an unfamiliar large codebase.

## Test the classifier after a freeze

The offline Jeff type adapter scored **271/474 (57.2%)** on request text alone after the normal confidence cutoff and fallback. The installed adapter scored 211/474 with the same input. With the usual intake wording, those scores were 203/474 and 169/474 respectively. The request-only variant was tried after inspecting these examples. The size adapter cleared the cutoff on **0/633** examples with the usual wording. Size decisions stay on the rules.

The December 27 outcome check found **zero eligible completed examples** created after the freeze. The `--at-intake` check uses explicit labels even on open requests. At the latest check, 11 of 12 labels were `FIX` and one was `FEATURE`. This snapshot includes the earlier groups of four and eleven requests. The counts below use each example once per comparison.

| Input on 12 tagged requests | Installed, raw | Candidate, raw | Installed, after fallback | Candidate, after fallback |
|---|---:|---:|---:|---:|
| Usual intake wording | 8/12 | 9/12 | 2/12 | 3/12 |
| Request only | 10/12 | 10/12 | 3/12 | 8/12 |

With the request alone, both adapters made the same number of correct predictions. The candidate cleared the 0.8 confidence threshold nine times, seven correctly. The installed adapter cleared it twice, both correctly. The default rule on its own got 1/12. How often the predictions were used explains the difference after fallback.

Always predicting `FIX` would score 11/12 on this mix. **The earlier 57.2% remains unconfirmed.** This small, skewed sample cannot establish accuracy on future tasks. The comparison used the saved adapters on CPU without retraining. Model selection, intake formatting and size routing stayed unchanged.

Record the UTC cutoff when the evaluation data is frozen. Use a saved private adapter bundle and the actual cutoff for that bundle.

```sh
PYTHONPATH=plugin/lib python3 -B bench/jeff_specialists.py \
  --confirm "$HOME/sampo-candidates" --after 2026-12-27T07:17:25Z
```

The confirmation compares the installed and candidate task classifiers on the same newly created tagged requests. It checks the saved candidate files, strips the labels and compares both intake wording and clipped request text at the existing confidence threshold. It skips incomplete timestamps and excludes older normalized repeats. Add `--at-intake` to run the separate check on all eligible requests, including open tasks. It uses explicit request labels and checks for repeats after clipping. It does not add open requests to training data. The two cohorts can overlap.

Set `JEFF_DEVICE=cpu` to repeat the CPU evaluation. This hides CUDA and uses the PyTorch reference implementation in the evaluator process, so an installed GPU-only attention library cannot select a GPU kernel. The isolated environment also preserves an existing `CUDA_VISIBLE_DEVICES` limit when using other devices.

An empty cohort makes no model calls. Otherwise the command evaluates both models locally on both inputs. If normal inference is off, only a separately authorized offline evaluation should use `--allow-local-eval`. The command leaves model selection and size routing unchanged.

## Why the original six failed

The December 26 run scored **0/6**. Three event streams survived. Their call and token counts match the recorded aggregate. The other three temporary directories had been removed. I repeated their conditions independently, with new event logs. A reproduction can explain a plausible failure mode without establishing the exact cause of a past answer.

| Original attempt | Evidence and failure |
|---|---|
| Qwen 4B, alignment by request | The plan failed validation. Its field-by-field repair had five change steps and four criteria. No edit reached the package. |
| MiMo 9B, alignment by request | It broke invoice rendering and stalled. The worker twice tried to run a script outside its permitted files. Smith restored three files when the regression check failed. |
| Qwen 4B, alignment with example | The changes still failed tests. The model rewrote the same module repeatedly, missed exact edit targets and exhausted its local allowance after 88 calls. |
| Qwen 4B, interval arithmetic with example | Smith closed the task despite a hidden-test failure. The new control repeated this outcome. The three public examples did not cover the full arithmetic contract. |
| Qwen 4B, wrapping with example | The original edits failed all three checks. In the new control a word-splitting loop stopped consuming characters and the worker hit its 360-second deadline. |
| Qwen 4B, second alignment by request | The original finished without a package change. The new control proposed a command ending in `\|\| true`, so its check could never disprove success. Smith rejected that plan. |

The three new Smith controls also scored 0/3. They used 113 recorded calls and at least 1,403,920 tokens. The wrapping timeout may have cut off usage reporting. The controls are separate from both six-attempt comparisons.

The guided worker now prefers a runnable check in the project when a generated check lives in the journal. A passing regression command gives the worker feedback. The separate evidence recorder still has to check every original criterion.

### Recheck the first answers with a local repair model

The experimental repair run reads only the first prompt and answer from each compact trace. It tries strictly path-labelled Python fences as well as complete module blocks. It calls the second model on format or test failures and audits a request when only old regression tests cover it. The repair model sees the original request, current source and visible failures. It gets at most two replies with a larger output allowance. The first reply counts toward the time and token budget even though the script reuses it.

```sh
PYTHONPATH=plugin/lib python3 -B bench/smith_repair.py --six "$HOME/smith-six" \
  --model qwen3.5:9b --evidence "$HOME/smith-repair"
```

Treat these as new attempts. The workflow was designed after inspecting failures on these tasks, so improvement here would need confirmation on different work.

### Measure one call per task

Run each of the eight extra tasks once, using the original starting prompt. This variant also recognizes complete Python files in path-labelled fences or a group of module blocks sharing one closing marker. A single unnamed Python fence must have an unchanged first-line module docstring matching exactly one file. Ambiguous paths, duplicate files, missing boundaries and answers cut off at the output limit fail. The files stay in the experiment.

```sh
PYTHONPATH=plugin/lib python3 -B bench/smith_repair.py --single-holdout \
  --model qwen3.5:9b --evidence "$HOME/smith-single"
```

To audit the comparison, run the holdout command a second time with `--model mimo-v2.6:9b` and a fresh directory named `$HOME/smith-mimo`. Then replay the saved answers without asking a model. This reruns candidate code in the same isolated grader. Use only your own benchmark traces.

```sh
PYTHONPATH=plugin/lib python3 -B bench/smith_results.py \
  --six "$HOME/smith-six" --qwen "$HOME/smith-holdout" --mimo "$HOME/smith-mimo" \
  --repair "$HOME/smith-repair" --single "$HOME/smith-single"
```

This replay checks the compact attempts, first replies, the new single-call run and the simulated fallback orders. The normal planner has its own scores from `smith_tasks.py`. The first-reply replay always takes the first answer, even when a later try succeeded. It counts all its input and output tokens. It never selects an answer by inspecting hidden results.

### Reproduce the larger model runs

The commands below use new private folders for every generation. Only the two `smith_large.py` commands and the `smith_sample.py` command without `--compare` need local model permission. When an isolated evaluation has been authorized separately, add `--allow-local-eval` to those three invocations. The other commands recheck saved results without a model call. They execute candidate code in the grader. Keep the local server free of other jobs and run one generation at a time.

```sh
export PYTHONPATH=plugin/lib
python3 -B bench/smith_large.py --model gpt-oss:20b --evidence "$HOME/smith-oss"
python3 -B bench/smith_large.py --model gemma4:12b --evidence "$HOME/smith-gemma"
python3 -B bench/smith_patch.py --model gpt-oss:20b --evidence "$HOME/smith-oss"
python3 -B bench/smith_patch.py --model gemma4:12b --evidence "$HOME/smith-gemma"
python3 -B bench/smith_sample.py --evidence "$HOME/smith-fresh"
python3 -B bench/smith_sample.py --evidence "$HOME/smith-fresh" --compare "$HOME/smith-oss"
python3 -B bench/smith_probes.py --self-test
python3 -B bench/smith_probes.py --original "$HOME/smith-oss" --fresh "$HOME/smith-fresh"
python3 -B bench/smith_probes.py --original "$HOME/smith-oss" --repair "$HOME/smith-repair" \
  --qwen "$HOME/smith-holdout" --mimo "$HOME/smith-mimo" --single "$HOME/smith-single"
```

The patch reports verify prompts, selected files, visible outcomes and final grades. `first_reply_audit` and `patch_audit` are in the order of `attempts`. They share first replies, so their tokens overlap. First-call times for those replays were not measured separately. The two-draw totals combine the first GPT-OSS replies and the fresh run. Each generation used the same installed weights. A model load can count toward active time. Waiting between tasks for free memory is excluded.

The last command also needs the smaller-model runs described above. It tests the publicly accepted answers again. The `prior` section lists those answers with one-based case indices within each run. The separate [cross-package evaluation](local-transfer.md) covers 12 additional tasks.

To reproduce the fallback estimates, use the private traces from the earlier sections.

```sh
PYTHONPATH=plugin/lib python3 -B bench/smith_cascade.py --fresh "$HOME/smith-fresh" --original "$HOME/smith-oss" \
  --qwen "$HOME/smith-holdout" --mimo "$HOME/smith-mimo" --single "$HOME/smith-single"
```

The optional `--native` comparison uses the separate experimental `smith_native.py` on `PYTHONPATH`. The snapshot used here is in commit `be56edfcd5` on `claude/native-worker`. If the revision is available locally, export it into a separate directory before replay.

```sh
reader_dir=$(mktemp -d)
git show be56edfcd5:bench/smith_native.py > "$reader_dir/smith_native.py"
PYTHONPATH="$reader_dir:plugin/lib" python3 -B bench/smith_cascade.py --native \
  --original "$HOME/smith-oss" --fresh "$HOME/smith-fresh" --qwen "$HOME/smith-holdout" \
  --mimo "$HOME/smith-mimo" --single "$HOME/smith-single"
```

The exact module digest for each reader is in `fallback` in the [results](../bench/smith_large_results.json). A different reader can change the outcomes. The results use `original` for GPT-OSS, `mimo` for MiMo 9B, `qwen` for Qwen 4B and `single` for Qwen 9B.
