# Choosing a local model and checking its work

## Reference cards and calling cards

Stack cards give an agent reference material. `sampo lib stats` shows what Sampo supplied automatically
and what the session explicitly read. A calling card runs an operation and checks the result. A successful
card call only establishes that operation’s outcome.

## Find and use a calling card

A card gives a model a narrow operation with defined inputs and a checker. Start with `sampo card rank who calls parse` for a ranked list or `sampo card list` for the whole deck. Review `sampo card show py-outline` for the inputs. From the Sampo checkout, `sampo card call py-outline path=plugin/lib/sampo/core.py` returns the checked outline. A refusal or missing result leaves the question open.

The MCP integration offers three read tools. Use `card_find` to rank read cards, `card_show` to inspect one definition and `card_call` to run a named read card with a JSON object of inputs. Check the returned status before using its facts. An empty result is insufficient evidence for completion.

When cards are enabled, Sampo suggests matching calls during task creation. For example, `sampo task new "Find callers of saved_path" --type ANALYSIS --tier S --step "List saved_path callers" --ac "Report each call site :: sampo card call py-callers name=saved_path"` creates an analysis task with a check. A miss records a short pattern in the project. Smith can show a checked example from an earlier card test when the definition and cases still match. To request a reusable operation after a proven close, use `sampo task finish ID --card "rename a symbol across files"` with the real task ID. Omit paths and private data. If verification is still pending, retry just this request after the checks finish. Sensitive projects skip shared requests.

An invalid read-card call can return example JSON in `next`. Replace the sample values with real
worktree-relative paths. For example, `read-ranges` takes two arrays such as
`{"files":["app.py"],"ranges":["app.py:1-3"]}`. An input error leaves the working tree alone.

Use a short chain when you need both an outline and its callers. This example reads the Sampo checkout.

```sh
sampo card chain --read-only --max-chars 1800 --steps '[{"card":"py-outline","inputs":{"path":"plugin/lib/sampo/py.py"}},{"card":"py-callers","inputs":{"name":"saved_path"}}]'
```

The text budget covers all steps. Use `--full` instead of `--max-chars 1800` for complete text or `--json` for typed results. Inline chains accept up to eight steps. A failure stops later steps. If you allow writes, check the list of applied changes before retrying. Earlier edits can remain on disk.

For a second opinion on changed Python functions, `sampo audit scan --local` can use a keyless, unpriced loopback model. It checks each finding against a source quotation and shares a 120-second budget across functions. Verify suggestions independently.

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

Use `sampo card verify NAME --model PROFILE` to have one named local code model write the card a second time in a scratch copy and compare the results. It takes one profile, not a list, and the profile must be a local code profile. The card is marked proven only when both writers agree; a disagreement, or any failure to run, leaves it provisional, and the command exits 1. `pick` then ranks the proven card first. `--json` prints the status record.
