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

The [saved aggregates](../site/data/stats.json) cover recorded activity from **November 1 through December 24, 2026**. The file’s generation date is the date counts were refreshed. `snapshot_date` dates the previous export retained for sections such as decisions and proof history. Experiments have their own dates.

The [README chart data](../demo/figures/data.json) comes from the development checkout. The daily Git chart counts the first appearance of each task ID in commit subjects from November 26 through December 25. A batch import can produce many first mentions on the same day. The public release history can differ from the development history. The source count can be checked on a checkout of the same tree.

```bash
git grep -cE '^[[:space:]]*def test_' HEAD -- plugin/tests | awk -F: '{n += $NF} END {print n}'
```

## Benchmarks and illustrations

- [Coding comparisons](https://chasesunstrom.github.io/sampo/features/benchmarks.html) include the October 16 runs. The first duel remains a separate record. Each quality set has eight cases. A pass on a case means a majority of its three runs passed the hidden checks.
- The homepage’s long-goal experiment groups results by run and arm. The ceiling and floor are controls. Only `l002` includes both the standalone and local-model arms. Read each arm’s denominator before comparing. No local shadow builds were recorded in this snapshot, so it cannot establish model parity.
- The README’s hook timings were measured November 5. The task-type classifier was evaluated November 10 on held-out projects. A classifier score says how well the model routed requests. It does not measure the quality of its code.
- The Claude Code [recording](../demo/live.mp4) and [still](assets/screens/claude-code.png) show a seeded example from November 8. The diagrams and example terminal transcripts illustrate workflows.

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
