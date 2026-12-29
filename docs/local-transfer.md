# Can a worker handle changes outside Ledger?

The first December 27 evaluation has 12 new requests. A [second evaluation](#six-larger-changes-in-python-and-javascript) uses six larger changes across two languages. Each starts from an unchanged package. A correct solution must preserve existing behavior and satisfy the new request. No model performance is implied by the calibration results.

| Input | Tasks | Scope |
|---|---:|---|
| Stockroom | 4 | One module per reference change. Reservation, transaction replay, exact shipment selection and snapshot parsing. |
| Readings | 4 | Three modules per reference change. A report bug, a refactor, exact interpolation and state transitions. |
| Graphics | 4 | Four real Sampo modules totaling 1,757 lines, with file selection left to the worker. |

The first two packages were written for the evaluation. The graphics inputs come from `plugin/lib/sampo` at `dabb7fff85bc8dc36495c3c24f44a78667e89532`, imported in the grader as `graphics`. The loader uses a matching local file or retrieves the exact version from local Git history. A shallow checkout with changed source files needs that revision locally.

## What the controls establish

The [frozen manifest](../bench/transfer/manifest.json) records each public input, independent check, reference solution and partial fix separately. Its SHA-256 digest is `36650672831da28b70fe92a19f84182adb56a0fcb2bf962326a41544b760863d`. The grader checks these fingerprints before exporting tasks and before accepting a submission.

All **72 checks** produced the expected outcomes on December 27. Each cell counts packages that passed the indicated suite.

| Candidate | Existing checks | Independent checks |
|---|---:|---:|
| Starting code | 12/12 | 0/12 |
| Partial fix | 12/12 | 0/12 |
| Reference change | 12/12 | 12/12 |

Each partial fix reached the test and failed an assertion. The compatibility checks for the four larger tasks compare the changed behavior against a separate, unchanged copy of the relevant module where appropriate. Passing a finite test set cannot establish that all implementations are correct.

## Independent replay of the Qwen run

The native worker at `367a576e1e694666fc078f84b582030576689543` recorded **12/12 passes** on the first attempt per request, including repairs. Its server reported the model as `qwen4-35b`. On December 27 the [offline audit](../bench/smith_transfer_audit.py) reproduced every one of the 39 requests from the public export, earlier replies and public checks. It reran all 25 checks, allowing only unittest's elapsed time to vary. It rebuilt all 20 changed modules from the replies and matched the saved files before independently grading the batch. Reverting any one changed module made at least one required check fail.

| Stage | Recorded replies | Input and output tokens |
|---|---:|---:|
| Writing and repairing code | 17 | 290,692 |
| Writing tests | 13 | 271,792 |
| Judging failures | 9 | 202,782 |
| Total | 39 | 765,266 |

The five additional code replies followed two truncated answers, two patch errors and one regression failure. The total was 449,431 input and 315,835 output tokens in 5,982 summed task seconds. Three tasks ran concurrently. The worker allowed eight code attempts and 1,800 seconds per task. It supplied every source file on every task. These results do not measure finding files in a checkout. They also do not isolate model quality from the worker, hardware or budget.

### What the tests missed

Only **5 of the 12 model-written suites** accepted the reference solution and rejected both the unchanged package and the incomplete fix. Six failed on both the submission and the reference. The remaining suite missed an incorrect tie-break in shipment selection. All nine judgments blamed the test. The model wrote and judged its own tests. This run gives little evidence that the judge can spot a wrong implementation.

The replay also captured the tests left in the worker after those nine judgments and reran them on four inputs. A failure counts as detection only if a test method ran and failed or raised an error.

| Tests | Passed the submission | Passed the reference | Detected unchanged code | Detected partial fix | Passed reference and detected both |
|---|---:|---:|---:|---:|---:|
| As written | 6 | 6 | 9 | 11 | 5 |
| After judgment | 12 | 12 | 9 | 11 | 9 |

The journal, shipment and snapshot suites all failed to import on unchanged code. They never reached a test method there. Only shipment accepted the partial fix. The judge removed false alarms on these submissions, but the trial contained no independently failing submission to show how it would handle a real defect.

Four additional probes were written after reading the submissions. They leave the frozen grade unchanged.

- Both the journal and snapshot submissions refused valid Python iterables implemented with `__getitem__` and `IndexError`. Their references handled these inputs.
- Both the icon submission and the reference lost a tab in a symbol prefix containing an ampersand when parsed back from XML.
- Both journal implementations allowed an initially negative balance corrected by the first transfer. A future request should specify whether a negative starting balance is valid.

The recorded prompts showed no hidden test or reference input. The original host could read the grader. A replay cannot certify isolation, server retries, prior training exposure or the origin of a private log. The counts cover completed replies in the log. No production routing changed.

To repeat the audit, use a Linux checkout with Landlock, the frozen Git revision available locally and the private evidence directory from the original run. The audit verifies the worker digest before loading it. It makes no model calls and writes no changes to the evidence.

```sh
PYTHONPATH=plugin/lib python3 -B bench/smith_transfer_audit.py "$native_evidence"
```

## What happened on GPT-OSS 20B

**The worker certified 0 of 12 tasks. Five of the 11 recoverable submissions passed the independent checks.** The [saved scores](../bench/smith_transfer_results.json) count the missing record as an unsuccessful attempt. The local model ran once on December 27 under protocol `f10ba2ddc33591e6e546c06b232ee775ea88ffabc48b5151050587a78033d95a`. All submissions were selected before independent grading.

The first controller used `sealed.json` for both the shipment task named `sealed` and the final batch seal. The seal overwrote that submission. The normal grader refused the mismatch before opening independent tests. The [one-time offline audit](../bench/smith_transfer_first.py) accepts only the original plan and seal, verifies every remaining answer hash and replays its public decisions before grading. The shipment answer was never resampled. The other 11 records account for **29 calls, 67,829 input tokens, 28,042 output tokens and 210.83 seconds**. Full-batch cost is unknown.

| Package | Confirmed passes | What went wrong |
|---|---:|---|
| Stockroom | 1/4 | The expiry change passed. The journal and snapshot implementations accepted booleans where integers were required. The shipment record was lost. |
| Readings | 1/4 | The reconnect fix passed. The other changes missed runtime replacement of a shared function, requests for earlier timestamps or the correct import for a caller. |
| Graphics | 3/4 | The icon, frame and activity changes passed. Rectangle handling replaced an image argument with an integer. All four file selections included the required source. |

Every recoverable candidate passed the existing tests. Each generated suite parsed, but 76 of 104 test methods failed the exact quotation or minimum length check, including seven with no quotation. One bad method rejected the whole file. That decision prevented the worker from testing any of these candidates against its own new checks.

In a separate replay, running those suites as written showed that seven also failed on the reference solution. One accepted the unchanged package. Only three recognized the reference while rejecting the original and partial fix. Ignoring quotations alone would have certified just **one** of the saved proposals at that point. No repairs were simulated and no score was changed. This is a reason to improve the tests before trusting automatic approval.

To reproduce the partial audit with the original private evidence, use `PYTHONPATH=plugin/lib python3 -B bench/smith_transfer_first.py "$original_run"`. The command prints no source code or model replies.

### Worker settings

The [current protocol](../bench/smith_transfer_plan.json) pins the corrected controller. It stores each submission as `answer-<name>.json` and reserves separate paths for the public inputs, plan and seal. The worker, prompts, model, budgets and task fingerprints match the first run. Eight requests go straight to a code prompt. Four start with file selection.

| Setting | First run |
|---|---|
| Model | GPT-OSS 20B, local ID `f38aa0c53da5`, low reasoning, temperature 0, seed 42 |
| Budget | 360 seconds per request, including public tests. Context of 24,576 tokens |
| File selection | Above 34,000 source bytes, ask for a ranked list of paths from module names and symbols. Allow 512 output tokens. Use word overlap if the answer contains no valid path |
| Implementation | One patch and up to two repairs, at most 6,144 output tokens each |
| Test writer | One separate call of up to 4,096 output tokens after a regression pass. It sees the request and selected original files, with no proposed solution |
| Acceptance | Regressions pass and a generated suite exposes a failure in the original, then passes on the candidate. Each test must quote the request |
| Grading | Seal all 12 answers first. Independently test the saved regression-passing candidates, including any the worker declined to certify |

The [worker](../bench/smith_blind.py) runs in a fresh process with access to the two worker scripts, system libraries, temporary storage and one public case. The [controller](../bench/smith_transfer_run.py) reconstructs each request from the public history. It runs candidate code and generated tests in separate confined processes. The [patch reader](../bench/smith_blind_reader.py) is the parser from `be56edfcd5`. It can assemble a proposal across multiple selected modules in memory. It cannot change the checkout.

A complete run counts a task in `passed` only when the worker accepts the change and it passes independent tests. `independent` also includes correct submissions the worker rejected. A generated test can misread the request. The report counts both false acceptances and false rejections among submitted candidates. An attempt with no candidate stays in the denominator. Missing token counts are flagged in `unmetered`. Timing for an interrupted attempt ends at its last checkpoint.

### Run the corrected controller

Use a disposable Linux checkout with Landlock and the specified local model. Choose a new private directory outside version control. The controller refuses changed worker files, prompts and input fingerprints. Preparation and grading run offline. Only `--run` requests inference, directly from the loopback Ollama service. It leaves Sampo’s normal model settings alone.

```sh
export PYTHONPATH=plugin/lib
run_dir="$HOME/transfer-evaluation"
python3 -B bench/smith_transfer_run.py --prepare "$run_dir"
python3 -B bench/smith_transfer_run.py --run "$run_dir"
python3 -B bench/smith_transfer_run.py --grade "$run_dir" > "$run_dir/scores.json"
```

If an unsealed run stops, repeat `--run` with the same directory. Completed requests are retained and an interrupted request counts as a failed attempt. No extra model call is allowed for it. Grading checks the saved answers against the seal and replays the public decisions for every case before loading independent tests. Keep the directory private. It contains generated source and test output.

## Six larger changes in Python and JavaScript

The next six requests use two larger packages from the same Sampo revision. The Python fixture contains 12,498 lines and the browser JavaScript fixture contains 9,159. The Python fixture locates its vendored drawing library locally and omits unrelated CLI and filesystem dependencies. JavaScript runs under Node with a small DOM fixture. These tests do not establish visual correctness in a browser.

Each reference changes two files. The original packages and all six deliberately incomplete fixes pass the existing tests and fail the independent checks. All six reference changes pass both suites. Reverting any one of their 12 edited files causes a failure. The private evaluation files are excluded from version control. The worker receives only the public export, one task at a time. The [frozen plan](../bench/smith_workspace_plan.json) pins the public export and grader separately.

The [worker](../bench/smith_workspace.py) starts with the request, existing tests, a file list and a symbol index. It can ask for whole files or inclusive line ranges. A second read is available before the first successful edit. Up to 35,000 source bytes fit across both reads. One rejected hunk discards the entire proposed patch. The worker may submit up to four patches, touching only existing files and regions it read.

After a regression pass a separate prompt asks for tests using the original source. It never includes the proposed edits. A test file must load and expose a failure in the unchanged package. One rewrite is allowed for an unusable test file. A passing submission needs the existing tests and the generated checks to pass. Repairs use the same checks. There is no requirement to quote the request. The last regression-passing proposal is retained for independent evaluation even if the worker declines to accept it.

The [controller](../bench/smith_workspace_run.py) uses loopback GPT-OSS 20B with a 24,576-token context, temperature zero, seed 42 and 420 seconds per task. Code and repairs use medium reasoning, with up to 8,192 output tokens. Selection and tests use low reasoning and limits of 1,024 and 4,608 tokens. All calls count, including rejected patches. An unfinished call counts as unmetered. The elapsed time of an interrupted attempt ends at the last checkpoint.

### First run on the six larger tasks

**GPT-OSS 20B submitted 0 of 6 changes.** The [sealed results](../bench/smith_workspace_results.json) include three Python tasks and three JavaScript tasks. No patch reached the existing tests, so this run measures failures before correctness could be evaluated. It provides no evidence about the accuracy of automatic approval.

| Task | What happened before submission | Calls | Seconds |
|---|---|---:|---:|
| Python 1 | One requested file exceeded the remaining read budget. All four coding replies reached the 8,192-token limit without patch text. | 5 | 289.8 |
| Python 2 | One requested range exceeded the remaining budget. Four coding replies ended normally with no text. | 5 | 6.2 |
| Python 3 | The second selection yielded one file. The code reply had no text and the repair request returned HTTP 500. | 4 | 4.1 |
| JavaScript 1 | The second selection yielded two files. The code reply hit its limit and the repair request returned HTTP 500. | 4 | 127.8 |
| JavaScript 2 and 3 | Each first selection was a refusal. Both second selections hit the 1,024-token limit. | 4 | 42.6 |

The controller recorded **22 calls in 470.5 seconds** on December 27. The 20 metered replies used 120,989 input and 43,855 output tokens. The two server errors had no token counts. The local server logged unknown tool names during the five empty, normally ended coding replies and both HTTP errors. The first controller sent no tool definitions and read only the text field. Its records cannot recover any missing tool arguments.

Four repair calls repeated earlier requests with identical settings. They accounted for 34,706 input and 16,514 output tokens. The next run changes those retries and the tool interface. Neither controller changes Sampo's normal model routing.

### Reproduce the larger run

Use Linux with Landlock, the pinned model and a compatible Node installation at `/usr/bin/node`. The commands require the private evaluation package and a new run directory. Only the run command makes model calls. Keep the directory private. It contains prompts, code and test failures. The separate grader takes the complete batch of selected answers after the controller verifies the seal and replays all public checks.

```sh
export PYTHONPATH=bench:plugin/lib
umask 077
python3 -B "$evaluation/challenge.py" --public > "$private/public.json"
python3 -B bench/smith_workspace_run.py --prepare "$private/run" --public "$private/public.json"
python3 -B bench/smith_workspace_run.py --run "$private/run" --isolated-inference
python3 -B bench/smith_workspace_run.py --export "$private/run"
python3 -B "$evaluation/challenge.py" --grade "$private/run/answers.json" > "$private/scores.json"
python3 -B bench/smith_workspace_run.py --report "$private/run" --scores "$private/scores.json"
```

The optional `--stop-at` takes a UTC timestamp and leaves time for a full attempt before starting another task. Use the same run directory to resume. The controller keeps prior records and will never start another draw for an interrupted task. The report verifies the public history and joins the supplied grader results by task. It trusts the operator to supply the original independent scores.

### Development run with explicit tool calls

A [second controller](../bench/smith_workspace_tools.py) declares functions for requesting source, proposing a patch and supplying tests. It offers only the functions available at that stage. Each reply can propose one call. The controller converts its arguments into input for the same isolated worker. The model has no shell or direct filesystem access. Text answers still go through the same checks. An unavailable or malformed call, an empty reply and a length cutoff each produce a different correction on the next attempt.

The [development plan](../bench/smith_workspace_tools_plan.json) pins the original worker, budgets and model. It also changes code generation to low reasoning. Within each of selection, implementation and test writing, calls start with seed 42 and increase by one. Temperatures are 0, 0.2, 0.35 and then 0.5. The controller records the request digest, the visible reply and any tool calls. Before exporting answers, it reconstructs the model requests, checks the conversion of each reply, and runs the original public audit.

To reproduce it, use a fresh run directory and substitute `bench/smith_workspace_tools.py` for `bench/smith_workspace_run.py` in all four controller commands above. The grader commands stay the same. This version was designed after seeing failures on these tasks. It can measure progress on known work. A change in score cannot be attributed to the tool interface alone.

**The [tool run](../bench/smith_workspace_tools_results.json) also scored 0/6.** One Python proposal passed the existing tests. It failed the worker's tests and the independent checks. No JavaScript proposal reached the existing tests. Both runs used the same six requests and independently checked the saved answers after sealing.

| On the six requests | Text only | Explicit tools |
|---|---:|---:|
| Read any source | 4 | 3 |
| Read from both files changed by the reference | 1 | 1 |
| Submitted a regression-passing patch | 0 | 1 |
| Accepted by the worker | 0 | 0 |
| Passed independent grading | 0 | 0 |
| Model calls | 22 | 25 |
| Unmetered calls | 2 | 0 |
| Recorded input tokens | 120,989 | 183,023 |
| Recorded output tokens | 43,855 | 6,848 |
| Summed task seconds | 470.5 | 163.3 |

The tool run returned three read calls, four patch calls, 16 text replies and two truncated replies. All four patch calls belonged to the first Python task. Three patches passed the existing tests. The fourth could not be applied. The worker kept the last regression-passing edit for grading. On a separate replay the generated suite also failed four tests against the reference implementation. Its rejection of the proposal does not establish that its expectations were sound.

On the second Python task and the first JavaScript task, the model declined both file selections. The second JavaScript task used both selection budgets without a complete answer. The remaining Python and JavaScript tasks produced text declining the requested changes after reading source. There were no HTTP errors.

The file coverage comparison was made after scoring. It counts any read range in each reference file. Reading both whole files would require 36,868 bytes on the first two Python tasks, above the 35,000-byte limit. The other four file pairs fit. The only submitted patch changed one of the two reference files. The two runs offer little evidence about completing work across files. Both failed most often before a change could be tested.

### Can the reference patch fit inside the read budget?

**Yes, on all six known tasks.** The model scores above remain 0/6. A separate [offline selector](../bench/smith_workspace_context.py) proposed a pair of modules for each task using the public request, existing tests, filenames, definition boundaries and line sizes. It favors explicit paths and `module.member` names, then looks for matching filenames shared by packages and for requested definitions. It starts with half the budget per file and gives the larger file any space the smaller one leaves. It can see the complete public symbol index before the original model prompt truncates that index.

| Coverage on the same six requests | Text run | Tool run | Offline selector |
|---|---:|---:|---:|
| Read from both reference modules | 1/6 | 1/6 | 6/6 |

The [diagnostic](../bench/smith_workspace_context_results.json) checks the saved proposals against the public selector before comparing them with the private references. Four pairs fit in full. The largest selection used 34,992 of 35,000 bytes. For replacements and deletions it counts changed original lines. For pure insertions it counts an adjacent line. A stronger check converts the reference changes to diffs with three lines of context and runs the original worker's patcher inside the selected ranges. All six reproduced every reference byte.

We developed the selector after seeing these tasks and their earlier failures. It assumes a pair of modules and has no evidence yet on other tasks. The replay uses supplied solutions and measures access to context. It makes no model calls and leaves the sealed workers and scores unchanged.

To repeat it with the same private package, save the public selections first. Only the second command needs the trusted grading package on the Python import path.

```sh
umask 077
PYTHONPATH=bench:plugin/lib python3 -B bench/smith_workspace_context.py \
  --public "$private/public.json" > "$private/read-proposals.json"
PYTHONPATH="bench:plugin/lib:$evaluation" python3 -B bench/smith_workspace_context.py \
  --score "$private/read-proposals.json" > "$private/coverage.json"
cmp "$private/coverage.json" bench/smith_workspace_context_results.json
```

### Development run with automatic file selection

The [paired controller](../bench/smith_workspace_paired.py) supplies the first read from the public selector. Its [plan](../bench/smith_workspace_paired_plan.json) pins the selector, the controller and the previous tool protocol. After that first read the worker has the same opportunity to request more source, within the original 35,000-byte limit. The model must still supply its own patch and tests. The grader receives answers only after all six records are sealed.

The controller keeps the automatic read in the history so the original worker can replay it. The final report counts it separately and charges no model calls or tokens for that step. Replay regenerates the first read from the public task, checks the later requests and tool replies, then reruns the public checks. These are development tasks already used to diagnose file selection.

**The [paired run](../bench/smith_workspace_paired_results.json) scored 0/6.** All six implementation prompts included source from both required modules. Three proposals passed the existing tests, up from one with model-selected reads. Each of the three changed just one required module. None passed the independent checks.

| Same six requests | Model selects the first read | Automatic first read |
|---|---:|---:|
| Read from both required modules | 1 | 6 |
| Submitted a regression-passing patch | 1 | 3 |
| Passed independent grading | 0 | 0 |
| Model calls | 25 | 23 |
| Unmetered calls | 0 | 1 |
| Recorded input tokens | 183,023 | 238,670 |
| Recorded output tokens | 6,848 | 16,422 |
| Summed task seconds | 163.3 | 204.3 |

The first Python coding request returned HTTP 500. The stored selection and public replay confirm that the prompt included both modules. The failed call has no token counts or final read counters. On the other two Python tasks, the model declined the changes or returned text without a usable patch. None of the three Python requests reached the existing tests.

On all three JavaScript tasks the existing tests passed an incomplete edit. The first task's two generated test files redeclared an existing identifier and failed to parse. The second task's checks rejected the original code and the submitted edit, but they also rejected the reference solution. On the last task one test response hit the token limit and the next failed with a type error. None of the four test files sent to the public runner passed a separate replay against the reference solution.

The second JavaScript task also shows why a missing edit needs investigation. Both repair replies proposed changes to both modules. Each inserted an extra `*** End Patch` before the second file, so neither repair applied. Removing just that marker in a separate replay let both repairs reach the existing tests. Both failed while assigning a new property to a frozen object. The sealed submission and its grade are unchanged.

File access improved on these known tasks. The remaining failures include incomplete edits and unreliable tests. Both runs used GPT-OSS 20B. The timing includes server startup and local checks and is not a controlled speed comparison.

To reproduce, use a fresh run directory with the commands under [Reproduce the larger run](#reproduce-the-larger-run), substituting `bench/smith_workspace_paired.py` for `bench/smith_workspace_run.py` in all four controller commands. Add `--one` to the run command for at most one new attempt per invocation. Repeat until the batch is sealed. Interrupted attempts stay in the record.

### Development run with numbered edits

The [numbered edit controller](../bench/smith_workspace_edits.py) keeps the automatic read and numbers the visible lines. It gives the model the current windows without another file index or read request. The first change must cover both modules. A repair can leave one unchanged. A structured reply supplies the range and replacement text for each edit. The controller rejects overlapping changes and ranges that cross gaps in the displayed source. It translates a valid proposal to a single patch for the original isolated worker.

When a repair is malformed, the next attempt gets the edit error and retains the most recent public test failure. The separate test writer sees the original source and the public request. JavaScript test declarations run in their own block inside the existing script. Replay checks the request digest, original reply and resulting patch before the public checks run again.

The [plan](../bench/smith_workspace_edits_plan.json) uses the installed Qwen 3.5 9B model, local ID `56671c2ab938`, with thinking disabled and a 32,768-token context. It retains four implementation attempts, two test attempts and 420 seconds per task. The model, context size, prompt and editing method changed together. The results measure progress on known tasks and cannot isolate any one of those changes.

**[Qwen submitted 0 of 6 changes](../bench/smith_workspace_edits_results.json).** The existing tests ran on seven two-file changes across five tasks. All seven failed, so none advanced to test writing or independent grading. The previous paired run got three one-file changes through existing tests. Both workers finished zero tasks.

| Same six requests | GPT-OSS 20B, paired read | Qwen 3.5 9B, numbered edits |
|---|---:|---:|
| Tasks with a two-file change reaching existing tests | 0 | 5 |
| Submitted changes | 3 | 0 |
| Complete tasks | 0 | 0 |
| Model calls | 23 | 24 |
| Unmetered calls | 1 | 0 |
| Recorded input tokens | 238,670 | 300,452 |
| Recorded output tokens | 16,422 | 79,481 |
| Summed task seconds | 204.3 | 865.5 |

Of the 24 replies, six reached the output limit and ten failed edit validation. The remaining eight converted to patches. One of those failed Python compilation before testing. All three first Python replies used the full 8,192 output tokens copying large sections of source.

| Task | What stopped the change |
|---|---|
| Python 1 | The first answer copied too much source and reached the output limit. A shorter change removed a needed definition of `_digest`. The next edits crossed a gap in the visible lines or overlapped. |
| Python 2 | Two answers hit the output limit. The others tried to replace lines 685 through 750 across unread sections. Neither reached a test. |
| Python 3 | After a length cutoff, one change left a `return` outside a function. Both changes that reached the regression suite passed `None` to an XML parser. |
| JavaScript 1 | The first proposal left a module unchanged. The next two used an undefined `mount` or left a script incomplete. The last answer reached the output limit. |
| JavaScript 2 | Three proposals contained overlapping edits. The last left the live script incomplete. |
| JavaScript 3 | An overlap, a length cutoff and an unchanged module left one attempt. It exported `chooser` without defining it. |

Replaying the public actions and repeating the independent grading produced the same report. No private answers or test contents are included here. These results give no reason to switch Sampo’s normal worker to the numbered format.

To repeat the trial, follow [the larger run instructions](#reproduce-the-larger-run) with a fresh directory. Substitute `bench/smith_workspace_edits.py` for `bench/smith_workspace_run.py` in all four controller commands. Only `--run --isolated-inference` calls a model. Add `--one` to stop after each new task. Use the unchanged independent grader after export.

## Does Smith show the right files to the planner?

In this checkout, 190 of the first 200 Git paths were archived Sampo notes. A request about Smith started without any Python files in that list. The planner and closing review now put explicitly named paths and task IDs first. Smith also matches names and folders against request terms. When more than 200 paths are tracked, up to 60 recent files can take two of every three remaining positions. Recent files are ranked by frequency across the last 24 first-parent commits with ties going to the most recent. The optional log supplies filenames only. Smith uses at most 4,096 of its entries and only promotes paths still tracked. If the log fails or times out, the request still determines the order.

Long searches spread the first 80 matches across files. An old task archive waits behind source matches unless named. Hidden matches never enter the ranking or the overflow count. Short searches retain Git order. The same ranked file list can be shortened to fit smaller model contexts.

### Replay against past changes

On the final group of 100 commits, **82** modified an existing file with one of the measured source extensions. Of those, 69 changed several such files. At 200 paths Smith included every target for 33 of the 69 and at least one target for 77 of the 82.

| Order on the final group | Any at 20 | All at 20 | Any at 200 | All at 200 | Paths found at 200 |
|---|---:|---:|---:|---:|---:|
| Original Git order | 0 | 0 | 0 | 0 | 0/319 |
| Git order without `.sampo/` | 0 | 0 | 0 | 0 | 0/319 |
| Recent frequency without `.sampo/` | 63 | 23 | 67 | 27 | 174/319 |
| Request alone | 35 | 10 | 48 | 19 | 84/319 |
| Smith with request and recent edits | 70 | 23 | 77 | 44 | 218/319 |

The [replay](../bench/smith_context_replay.py) walks three successive groups of 100 non-merge commits on the first-parent chain ending at `38024ef90f`, newest first. It uses each commit subject as the request and only its parent's tracked paths and history as the available files. Targets are existing modified Python, JavaScript, TypeScript, JSX, TSX, CSS, HTML and shell files outside `.sampo/`. It excludes new, deleted and renamed paths. Subjects written after a change can name the solution. Edits also cluster in time. This measures file discovery in one repository. It cannot establish whether a model would choose a correct fix.

We adjusted how much space recent files get using the first two groups. With the final ranking, all targets fit in 200 slots on 17/75 and 32/96 eligible commits in those groups. At 20 slots, recent frequency alone did better on the second group, covering all targets on 20/96 versus 17/96. The final group was scored after choosing the ranking. The [full results](../bench/smith_context_results.json) include 50 and 100 slots too.

Reproduce with a full Sampo checkout containing the pinned history. This command does not invoke a model or change the checkout.

```sh
PYTHONPATH=plugin/lib python3 -B bench/smith_context_replay.py | cmp - bench/smith_context_results.json
```

## Evaluate another worker on the 12 Python tasks

Fix the worker revision, prompts, file selection, model, budgets, retry rules and acceptance rule before exporting requests. Use a disposable Linux checkout with Landlock. Run the worker in a separate directory without access to the grader source, references or repository history. Use only the exported inputs. The control and grading commands execute code in the isolated test runner. None of these commands calls a model.

```sh
export PYTHONPATH=plugin/lib
python3 -B bench/smith_transfer.py --self-test
python3 -B bench/smith_transfer.py --public > "$HOME/transfer-public.json"
```

Every entry has `name`, `message`, `base` and `regression`. The worker can inspect the source and run the regression tests. For large inputs, make the complete path list available and let the worker select files. Retain the selected answer for every request before grading. Save each answer as a JSON object mapping package-relative paths to complete changed Python modules. The grader restores unmentioned files. The 48,000-byte limit applies to the changed modules combined. Empty submissions, deletions, test edits and paths outside the package are rejected.

```sh
python3 -B bench/smith_transfer.py --grade expiry --edits "$HOME/transfer-answers/expiry.json"
```

Grade all 12 once. Count missing and invalid answers, timeouts and abstentions as failures. Record visible passes that failed independent checks. Report all calls, elapsed time and input and output tokens, including planning, test generation, failed attempts and repairs. Keep hidden outcomes away from the worker. Reusing the same cases for tuning makes subsequent scores exploratory.
