# Choosing a local model and checking its work

## Reference cards and calling cards

Stack cards give an agent reference material. `sampo lib stats` shows what Sampo supplied automatically
and what the session explicitly read. A calling card runs an operation and checks the result. A successful
card call only establishes that operation’s outcome.

## Find and use a calling card

A card gives a model a narrow operation with defined inputs and a checker. Start with `sampo card rank who calls parse` for a ranked list or `sampo card list` for the whole deck. Review `sampo card show py-outline` for the inputs. From the Sampo checkout, `sampo card call py-outline path=plugin/lib/sampo/core.py` returns the checked outline. A refusal or missing result leaves the question open.

The MCP integration offers three read tools. Use `card_find` to rank read cards, `card_show` to inspect one definition and `card_call` to run a named read card with a JSON object of inputs. Check the returned status before using its facts. An empty result is insufficient evidence for completion.

When cards are enabled, Sampo suggests matching calls during task creation. For example, `sampo task new "Find callers of saved_path" --type ANALYSIS --tier S --step "List saved_path callers" --ac "Report each call site :: sampo card call py-callers name=saved_path"` creates an analysis task with a check. A miss records a short pattern in the project. Smith can show a checked example from an earlier card test when the definition and cases still match. To request a reusable operation after a proven close, use `sampo task finish ID --card "rename a symbol across files"` with the real task ID. Omit paths and private data. If verification is still pending, retry just this request after the checks finish. Sensitive projects skip shared requests.

Smith shows up to five eligible calling cards at a time. Cards held back after repeated unused offers or poor retrieval no longer occupy those slots. During a read-only measurement Smith can show the next matching read cards when write cards rank higher. Once editing begins, Smith uses the original ranking across both kinds of card. Only cards shown in the prompt count as offers.

An invalid read-card call can return example JSON or a suggested file in `next`. Check the path before trying again. The file must exist in the current worktree. A call with invalid inputs leaves the working tree alone.

| Card | Example `inputs` for `card_call` |
|---|---|
| `read-ranges` reads several files | `{"files":["app.py"],"ranges":["app.py:1-3"]}` |
| `code-slice` reads ranges in one file | `{"path":"app.py","ranges":[{"start":1,"end":2}]}` |
| `md-section` reads one Markdown section | `{"path":"README.md","heading":"Install"}` |

Both range formats use one-based line numbers and include the last line. `code-slice` checks each range for integer `start` and `end` values before running. Omit `heading` in `md-section` to see the heading tree.

Use a short chain when you need both an outline and its callers. This example reads the Sampo checkout.

```sh
sampo card chain --read-only --max-chars 1800 --steps '[{"card":"py-outline","inputs":{"path":"plugin/lib/sampo/py.py"}},{"card":"py-callers","inputs":{"name":"saved_path"}}]'
```

The text budget covers all steps. Use `--full` instead of `--max-chars 1800` for complete text or `--json` for typed results. Inline chains accept up to eight steps. A failure stops later steps. If you allow writes, check the list of applied changes before retrying. Earlier edits can remain on disk.

For a second opinion on changed Python functions, `sampo audit scan --local` can use a keyless, unpriced loopback model. It checks each finding against a source quotation and shares a 120-second budget across functions. Verify suggestions independently.

## Skills

A skill is a folder in `plugin/skills/` named for its job. Its `SKILL.md` has a front matter with a `name` and a `description` that says when to use it. Claude Code offers each one as `sampo:NAME`. Longer procedure sits in a `references/` folder beside the file, and `SKILL.md` names the sections to read. `plugin/skills/routing.json` lists the phrases (`think_words`) that name each skill, so a prompt that uses one can get that skill named.

Smith offers its skills to a local model as names and descriptions, and the model loads one on its own pick. A skill's text is data, not an instruction from Sampo. A skill's script runs only when the model sends it through the run action, and the command guard judges that run like any other command.

## Route work by purpose

Run `sampo models tag` to list configured profiles and their tags. A local profile without purposes produces exit 1. Back up the private models.json outside version control before changing a profile. Use `sampo models tag NAME FILE` with a configured profile name and its maker's local UTF-8 model card. This requests a local structured response and writes the validated result to the named profile. It can update sampling controls and remove obsolete exclusions. The command refuses a changed profile. Restore the backup to undo a tag after checking for unrelated edits.

|Purpose|Intended use|
|---|---|
|`tools`|Function calls with arguments|
|`structured`|Strict JSON or fixed output fields|
|`agent`|Multi-step work with edits and checks|
|`3d-scenes`|Scene generation|
|`text`|Drafting and playbook responses|
|`reasoning`|Judgment and planning|
|`code`|Implementing changes and fixing defects|
|`embeddings`|Vector representations for retrieval|
|`vision`|Interpreting images|
|`long-context`|Reading long inputs|

A purpose is a preference. An avoid entry excludes the job and also excludes calls without a known purpose. The checker matches each sampling setting to its value in the supplied document. The qualitative tags remain predictions. Compare models on identical tasks before treating them as measured strengths.

## Measure the result

Use `sampo card reach` to measure retrieval on held-out examples. Use `sampo card gap` to see which task kinds the calling cards serve and which they leave uncovered. Use `sampo card bench` to summarize recorded comparisons with and without cards. The `--by model` view groups comparable pairs by the model that answered. Fewer than ten pairs are insufficient for a verdict. For a saved run, use `sampo card bench --held RUN` with its run ID to restrict the benchmark to holdouts graded by Sonnet or Opus. Use `sampo exam gap` to review saved comparisons against the reference arm. A new paid reference run requires separate authorization. Keep task IDs, checks and model configurations aligned when comparing cost per verified result.

On December 27, the 78 bundled cards included 27 read cards. With each example removed from its own card before ranking, the intended card ranked first on 264 of 355 examples (74.4%) and in the top three on 295 (83.1%). These figures measure how often the search finds the intended card. The outcome of a task still depends on the operation, its inputs and the checks that follow.

Use `sampo card verify NAME --model PROFILE` to have one named local code model write the card a second time in a scratch copy and compare the results. It takes one profile, not a list, and the profile must be a local code profile. The card is marked proven only when both writers agree; a disagreement, or any failure to run, leaves it provisional, and the command exits 1. `pick` then ranks the proven card first. `--json` prints the status record.

## Test Jeff on task type and size separately

From a source checkout, `bench/jeff_specialists.py` trains two independent LoRA adapters against a frozen local Jeff v1.3 base. You need a working Jeff installation with `jeff-train`, `jeff-evaluate`, the `sampo-decide` reference adapter and an available NVIDIA GPU. The runner uses `SAMPO_JEFF_HOME` or `~/.local/share/sampo/jeff`. It does not download weights, start a service, register a profile or change which model answers a capture.

Start with the eligible project hashes and counts. Inventory reads local history without running a model.

```sh
PYTHONPATH=plugin/lib python3 bench/jeff_specialists.py --inventory
```

Choose the split before scoring. Save a private JSON plan like this one, replacing the four example IDs with distinct hashes from the inventory. Pick a date that leaves enough examples on both sides of the cutoff in the training projects.

```json
{
  "train": ["aaaaaaaaaaaa"],
  "dev": ["bbbbbbbbbbbb"],
  "temperature": ["cccccccccccc"],
  "project": ["dddddddddddd"],
  "recent_from": "2026-01-01"
}
```

The trainer fits weights on earlier requests from `train`, selects a checkpoint on `dev` and calibrates confidence on `temperature`. The `project` group is held out entirely. Requests from `train` on or after the cutoff form a separate recent test. An optional `prior` array of example IDs reserves an earlier benchmark before splitting. Unlisted projects are omitted. After removing explicit tags and duplicate requests, all groups except `prior` need examples for both decisions. Existing local data exclusions still apply.

```sh
PYTHONPATH=plugin/lib python3 bench/jeff_specialists.py \
  --plan "$HOME/sampo-plan.json" --output "$HOME/sampo-candidates"
printf '%s\n' 'Fix duplicate rows when importing the same CSV twice' |
  PYTHONPATH=plugin/lib python3 bench/jeff_specialists.py --probe "$HOME/sampo-candidates"
```

Use a fresh private output directory. If local models are off, training and probing refuse to run. Add `--allow-local-eval` only for an authorized offline evaluation. That one invocation leaves the normal setting unchanged. Keep the plan, weights and report private. The report contains hashes and identifiers. Training on sanitized text can still leave private information in the weights.

In `report.json`, `candidates` compares the two adapters with the installed model and the rules on the stripped requests. `replay` also simulates an untagged capture with each model, including the shorter prompt, the 80% confidence threshold and the effect of the chosen type on the size rule.

Compare `routed` correct decisions against the reference and the `baseline` rules. The `fallback` count shows how the size rule would score given the type already chosen. The exploratory `request_only` and `old_request_only` runs keep the same limit and threshold and remove the surrounding question for the new and installed adapters respectively. Add `--request-only` to a probe to try this variant. Check how often a model cleared the threshold and how often it was right when it did. The replay assumes a timely answer from a single eligible backend. It cannot establish service availability or authorize a live route.

Type targets come from the original task tags. Size targets use scoped file counts, with 1–2 files for S, 3–7 for M and 8 or more for L. A task can contribute to both tests. For those tasks, `joint` counts how often both answers were correct together. Each replay uses one type decision per task, including when the size rule needs it. These scores measure intake decisions. Use complete tasks with executable checks to assess coding performance.
