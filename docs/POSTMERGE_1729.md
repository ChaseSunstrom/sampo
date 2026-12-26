# Sampo post-merge verification for T-14545

The December 14 hand merge considered 15 lanes. Eight actually landed. The local night2/merge-now-1729.log summary agrees with the eight first-parent merge commits from bf91b88d52 (exclusive) to 244425adf7 (inclusive). The associated postmerge-1729-runA.log records waiting for CPU capacity. It supplies no pass.

## What changed

The list below comes from diffing each merge against its first parent under plugin/tests/test_*.py. Shared modules run once per selection.

|Lane|Merge|Test modules|
|---|---|---|
|T-14535|5fa2621210|test_pm_yield_bound, test_run_orphan|
|T-14484|8b8b5da9ea|test_callcards, test_mcp_cards|
|T-14358|fc31e97d4c|test_cost, test_guard_evasions|
|T-14368|369ea08627|test_cli_speed, test_lane_train|
|T-12782|b66a65acbf|test_lanes|
|T-12806|017479dea4|test_lanes, test_train|
|T-12482|a3f94130fc|test_lane_land, test_lanes|
|T-5743|244425adf7|test_close_gates|

Seven were held. T-14369, T-14533 and T-14357 later became reachable by 2ad697382b. T-14439, T-14359, T-14367 and T-14384 remain separate. A held branch earns no credit in this check.

## Findings and corrections

The first checks used isolated clones with two workers, private home directories, a closed network namespace and no live model access. At 95cd8629ed seven modules passed 576 tests in 179.6 seconds. An earlier selection at 68c3a7d71d included test_callcards and passed 465 tests. The remaining four large modules at 95cd8629ed ran 2,748 tests in 1,225.3 seconds. Five tests failed. Running just those cases at 244425adf7 reproduced three failures. All five reproduced at f648affcf1.

|Affected class|Cause and correction|Local regression result|
|---|---|---|
|test_lane_land.Land|The recovery changed the land contention message. Restore the text that friction._row classifies and retain the holder and lock details in 91830ea4a4.|14 passed|
|test_train.BehindAffected|The failure reader launched a second suite on a runner that did not understand record queries. In 6ff70212da skip lookups without the two declared options. Keep flaky passes out of the full-pass list.|13 passed|
|test_lanes.FreeFloor|The doctor and cleanup used different byte totals. In 07ca665e78 use one walk to measure both physical disk and regular files charged against the cap.|42 passed|
|test_lane_train.TrialMerge, two cases|Git required a committer identity even for the uncommitted trial. In 2ad697382b use the existing scratch identity only on that command. Refuse ambiguous failures. Verify the merged file and trunk note.|16 passed|

These checks do not release live claims, create an external cache receipt or close T-14545. The queue still references the operator's original cache file. All written evidence here remains inside Sampo.

## Combined run and follow-up

At 2ad697382b the combined run executed 3,977 tests across 502 jobs in 1,462.0 wall seconds, with 2,219.8 CPU seconds. **Two failed.** For reproduction, use python3 plugin/tests/run.py -j 2 with all twelve module names from the table, then the following additions.

```text
test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases
test_run.EnvClassified test_run.ClosureReuse test_train.ExcuseSitesKnownRed
test_train.EveryPathToTrunkIsReviewed test_cargo_disk test_pm_first_failure
test_train_first_failure test_land_refused_active
```

* test_lane_land.Land.test_ships_after_each_train recorded two grant handoffs for four trains. It passed in single-case comparisons at 244425adf7 and d1319ad207. A separate deterministic overlap reproduced a stale save in the final completion marker that could undo a newer permission update. Serialize the brief read and write in b3af40e8f1. This fixes a demonstrated race. Its contribution to the original two missing handoffs is uncertain. Only temporary local bare Git remotes were used.
* test_lane_land.StackedDependent.test_a_land_trains_the_dependency_before_the_dependent_that_sorts_ahead_of_it rejected a changed audit. The same task passed its audit on the two comparison builds, then failed a different assertion in the same test. Six additional runs showed the dependency correctly merged first every time, with the two changelog commits ending in reverse order. At 1bb7cae091 check the first-parent merges, require both completed tasks and each task's own later close. The audit condition remains unchanged. The one stale-audit observation has no definitive cause.

The focused rerun at 1bb7cae091 passed 104 tests in 111.5 seconds. It covered Land, StackedDependent, AuditSurvives, CloseLock and RestartClose in test_lane_land, plus the seven structural selections above. The previous five failures passed in the combined run and again within 351 checks at d1319ad207. These narrower selections establish recovery in the tested conditions. The 3,977-test run remains a failed run. No current whole-suite proof was issued.
