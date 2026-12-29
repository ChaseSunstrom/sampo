# How to read Sampo’s numbers and screenshots

The [Factory tour](https://chasesunstrom.github.io/sampo/#factory) shows a sample organization. The [development record](https://chasesunstrom.github.io/sampo/#record) shows Sampo’s own activity. [GitHub Actions](https://github.com/ChaseSunstrom/sampo/actions/workflows/test.yml) reports which tests actually ran on a given commit.

## December 26, 2026 snapshot

| Measure | Value | Source and limits |
|---|---:|---|
| Completed tasks | 2,917 | One per distinct task ID with a `task_done` event in the development ledger. |
| Evidence records | 31,173 | Every `evidence` event, including repeat runs. |
| Lane merges | 2,331 | Every `lane_merge` event. One task can have multiple lanes. |
| Guard blocks | 21,051 | Every `guard_block` event. This includes retries. |
| Test definitions | 46,054 | Lines beginning with `def test_` after optional whitespace under `plugin/tests`. This count includes fixtures and excludes dynamically generated tests. |
| Stack cards | 1,310 | Sum of the per-area card counts. |

The source counts refer to [the snapshot commit](https://github.com/ChaseSunstrom/sampo/tree/af3bb6617a9bd06d930931d9a9c28cefa8a4f167). The [saved aggregates](../site/data/stats.json) cover recorded activity from **November 1 through December 24, 2026**. The file’s generation date is the date counts were refreshed. `snapshot_date` dates the previous export retained for sections such as decisions and proof history. Experiments have their own dates.

The [README chart data](../demo/figures/data.json) comes from the development checkout. The daily Git chart counts the first appearance of each task ID in commit subjects from November 26 through December 25. A batch import can produce many first mentions on the same day. The public release history can differ from the development history. The source count can be checked on a checkout of the same tree.

```bash
git grep -cE '^[[:space:]]*def test_' af3bb6617a9bd06d930931d9a9c28cefa8a4f167 -- plugin/tests | awk -F: '{n += $NF} END {print n}'
```

## Benchmarks and illustrations

- [Coding comparisons](https://chasesunstrom.github.io/sampo/features/benchmarks.html) include the October 16 runs. The first duel remains a separate record. Each quality set has eight cases. A pass on a case means a majority of its three runs passed the hidden checks.
- The homepage’s long-goal experiment groups results by run and arm. The ceiling and floor are controls. Only `l002` includes both the standalone and local-model arms. Read each arm’s denominator before comparing. No local shadow builds were recorded in this snapshot, so it cannot establish model parity.
- The README’s hook timings were measured November 5. The task-type classifier was evaluated November 10 on held-out projects. A classifier score says how well the model routed requests. It does not measure the quality of its code.
- The Claude Code [recording](../demo/live.mp4) and [still](assets/screens/claude-code.png) show a seeded example from November 8. The diagrams and example terminal transcripts illustrate workflows.

## Completing a coding task

**December 26, 2026. None of six finished attempts passed every check.** One additional interval run was
interrupted by the operator and is listed separately in the [raw results](../bench/smith_tasks.json). An
attempt ending in a model error or budget stop counts as a failure. These are exploratory runs across
three tasks, including retries, with different levels of help. They cannot rank the models.

| Task | Local model | Starting point | Smith closed | Regression suite | Example | Held-out suite |
|---|---|---|---|---|---|---|
| Alignment migration | Qwen 4B | Request, pilot | No | Pass | Fail | Fail |
| Alignment migration | MiMo 9B | Request, pilot | No | Pass | Fail | Fail |
| Alignment migration | Qwen 4B | Example, pilot | No | Fail | Fail | Fail |
| Interval arithmetic | Qwen 4B | Example | Yes | Pass | Pass | **Fail** |
| Text and invoice wrapping | Qwen 4B | Example | No | Fail | Fail | Fail |
| Alignment migration | Qwen 4B | Request, retry | No | Pass | Fail | Fail |

The invoicing package has eight source modules and 35 original tests. The three requests come from the
[Ledger queue](../bench/spec-suite/queue_suite.py). Each attempt starts with its own fresh Git worktree.
The migration must update every caller, preserve compatibility and put deprecation warnings at the caller.
The interval task requires exact fractions, reflected operators, bounds and error handling. Wrapping has to
preserve paragraph breaks, handle different first-line and subsequent indents, split long words and change
invoice rendering.

In request mode Smith devises the plan and checks. In example mode the tree already has a failing test
and Smith gets `--verify 'python3 -m unittest discover -s tests'`. The wrapping specification supersedes
two existing expectations about long words and indented invoice notes. The example tree and independent
regression suite use those two revised expectations. No held-out test is placed in the model’s worktree.

The [runner](../bench/smith_tasks.py) requires a completed Smith close, changed package source and three
passing suites. After the process exits it copies the final package into clean read-only directories,
restores the regression tests and runs those, the example and the held-out tests separately. An unchanged
or rolled-back package may still pass regression tests. The interval run shows why closing on a visible
example gives insufficient evidence for the full specification.

The first three attempts used a pilot launcher with the same tasks and post-run grader. During the
experiment Smith gained a targeted question for missing acceptance checks and a warning about filtered
commands. The retry still failed. Runs used a 32,768-token profile, 32 initial steps with Smith’s normal
progress extensions and a 360-second outer timeout. The local duty limit can stop a run sooner. Token
totals count repeated context. The models can produce different results on another run.

### December 27 follow-up

A separate worker that returns whole Python modules passed **0/6** on the same cases. Starting with its
first answers and giving Qwen 9B up to two repairs raised that to **1/6**. Two other repairs passed visible
tests but failed independent grading. The normal Smith workflow still uses its own planner and tools.
[Read the failure analysis, token counts and eight additional tasks](local-capability.md).

### Larger changes across files

[Six larger tasks](local-transfer.md#six-larger-changes-in-python-and-javascript) use Sampo’s terminal
panels and dashboard charts. Each reference solution changes two modules. The existing tests pass all six
deliberately incomplete solutions. Independent tests catch all six and also catch each case where
one of the two reference changes is reverted. A submission has to pass the existing tests.
A complete result must also pass the independent suite and a worker-written test that exposed
a failure on the original code.

### Reproduce the coding tasks

Use a disposable Linux environment with Landlock, Git and Python. The grader self-test checks that every
starting package fails the new requirements and every reference implementation passes. It uses no model.
The other commands execute model-written code and require a locally installed Ollama tag. The runner checks
the local inference switch before starting a model. `--allow-local-eval` grants an exception for that
invocation only.

```bash
PYTHONPATH=plugin/lib python3 bench/smith_tasks.py --self-test
PYTHONPATH=plugin/lib python3 bench/smith_tasks.py --model qwen3.5-4b-32k:latest --task alignment
PYTHONPATH=plugin/lib python3 bench/smith_tasks.py --model mimo-v2.6:9b --task alignment
PYTHONPATH=plugin/lib python3 bench/smith_tasks.py --model qwen3.5-4b-32k:latest --mode example
```

## Finding a failure in a log

On December 26, 2026, three installed models read the output of Smith’s check formatter before and after the change. Each model had to return the exact `path:line` or `UNKNOWN` when no location appeared. These ten synthetic logs were separate from the eight examples used during development. Six cover compiler and test formats with progress messages, two cover Python, one has a short error and one has no location.

| Installed Ollama model | Correct before | Correct after | Prompt tokens before → after | Time before → after |
|---|---:|---:|---:|---:|
| `lfm3:1.7b` | 1/10 | 5/10 | 1,817 → 990 | 442 → 469 ms |
| `qwen3.5-4b-32k:latest` | 4/10 | 10/10 | 1,988 → 1,086 | 1,028 → 1,446 ms |
| `mimo-v2.6:9b` | 4/10 | 10/10 | 1,988 → 1,086 | 1,443 → 1,588 ms |

These are totals for one pass per version, in baseline-first order. Time is the sum of request times less Ollama’s reported load times, rounded per call. All three models used fewer input tokens and took longer. The smallest model still missed both Python cases, the short case and two TypeScript cases. This checks location extraction only. It cannot establish overall coding ability, throughput or cost savings.

[Raw results](../bench/smith_diagnostics.json) include the local model IDs. [The script](../bench/smith_diagnostics.py) sets temperature zero, seed 41 and a 64-token reply limit. Run it without `--model` to inspect the excerpts. For a paired run with an installed model, use the same script with the [original formatter](https://github.com/ChaseSunstrom/sampo/commit/e9e8c9ee42f86d48a7a50a5557061d5de870a545) and with this checkout.

```bash
baseline=$(mktemp -d)
git archive e9e8c9ee42f86d48a7a50a5557061d5de870a545 plugin/lib | tar -x -C "$baseline"
PYTHONPATH="$baseline/plugin/lib" python3 bench/smith_diagnostics.py --model lfm3:1.7b
PYTHONPATH=plugin/lib python3 bench/smith_diagnostics.py --model lfm3:1.7b
```

## Reproduce or update

From the repository root, build the site and verify that the committed chart files match their inputs. This needs no production dashboard.

```bash
python3 site/build.py _site
python3 demo/readme_figures.py --check
```

With Chromium available, this command opens the shipped Factory against its test hub. It writes 14 pages at desktop and phone widths in both themes. `org` is Overview. The saved reports use the fictional Northwind Labs team. Full-page screenshots can be taller than the viewport.

```bash
FACTORY_SERVED_SHOTS="$PWD/plugin/web/factory/design/shots/served" \
PYTHONPATH=plugin/tests:plugin/lib python3 -m unittest \
  test_factory_ui.Page.test_the_served_pages_reshoot_to_the_committed_sizes
```

Inspect the images and check the [Factory review record](factory-security.md) whenever the reviewed tree changes. The website build copies the tour images from that same folder.

Maintainers with the development ledger can run `python3 site/stats.py --activity` to refresh counts while keeping existing experiments and decisions. `python3 site/stats.py --tree` updates checkout counts and release history without reading the ledger. Run `python3 demo/readme_figures.py --refresh closed tests` for Git history charts. Review the diff and update dated text with it before publishing.
