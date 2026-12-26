# T-6619 CI sweep, 2026-12-18 UTC

Eight reports name a commit and the workflow `tests`. None gives a run ID, class or traceback. Each November 5 commit changed only Sampo's Genesis JSON. Under today's push filter **0 of 8** of these individual diffs would start the workflow. The historical test failures remain unattributed. A skipped push gives no passing test result.

## Member results

Each row compares the commit to its first parent. Counts give changed files and the number still eligible to trigger `tests` under the original workflow and the repair HEAD. The targeted green commit records the local regression checks below. A green shard commit remains pending for each member.

- T-3169 `eac9217ac8` • 3 files • push-eligible 2 → 0 • targeted checks green at `dee37b4832` • shards pending
- T-3211 `62b670013d` • 4 files • push-eligible 3 → 0 • targeted checks green at `dee37b4832` • shards pending
- T-3214 `9f9808e9c6` • 4 files • push-eligible 3 → 0 • targeted checks green at `dee37b4832` • shards pending
- T-3217 `946ea7e7a6` • 4 files • push-eligible 3 → 0 • targeted checks green at `dee37b4832` • shards pending
- T-3225 `264c4b024a` • 4 files • push-eligible 3 → 0 • targeted checks green at `dee37b4832` • shards pending
- T-3239 `da0207d52d` • 3 files • push-eligible 2 → 0 • targeted checks green at `dee37b4832` • shards pending
- T-3250 `a7def5f8eb` • 4 files • push-eligible 3 → 0 • targeted checks green at `dee37b4832` • shards pending
- T-3264 `10f14d7ab4` • 4 files • push-eligible 3 → 0 • targeted checks green at `dee37b4832` • shards pending

## Reproduction

The eight diffs contain 30 file occurrences. At each commit, workflow blob `20f42b4c638` used two shards and ignored `site/genesis/genesis.json`. The other 22 occurrences matched `site/genesis/moons-catalogue*.json` and could trigger a run. Commit `8e08b7b847` (T-3439, merged by `813d432e4f`) added that glob on November 6. Replaying the same diffs at that commit and integration `d2b7deb889` leaves zero eligible occurrences. The page code control still triggers CI. Pull requests retain their own trigger.

Replay the push filter from a checkout with the historical objects using Sampo's `release._ci_ignored` and the integration workflow. These are individual commit diffs. The original push ranges and hosted results are unavailable here.

```sh
PYTHONPATH=plugin/lib python3 -B - <<'PY'
import re
import subprocess
from pathlib import Path

from sampo import release

rows = re.findall(r"^- T-(\d+) `([0-9a-f]+)`", Path("research/T-6619-ci-sweep.md").read_text(), re.M)
assert len(rows) == len(dict(rows)) == len({rev for _, rev in rows}) == 8
for task, rev in rows:
    paths = subprocess.check_output(["git", "diff", "--name-only", rev + "^", rev], text=True).splitlines()
    assert paths and all(p.startswith('site/genesis/') and p.endswith('.json') for p in paths)
    counts = []
    for point in (rev, "8e08b7b847", "HEAD"):
        ignored = release._ci_ignored(".", point)
        assert ignored and not any(g.match("site/genesis/index.html") for g in ignored)
        counts.append(sum(not any(g.match(p) for g in ignored) for p in paths))
    print(task, rev, len(paths), counts)
    assert counts == [len(paths) - 1, 0, 0]
PY
```

## Evidence from the stopped lane

The December 2 logs `~/.cache/claude-ops/T-6619/shard{1,2,3}.log` at `3844b4de3d` show 637, 993 and 816 tests. Nine Fold failures, nine LanePilot failures or errors, one KnownVars failure and one MapRoom failure were visible before the deadlines. The follow-up `shard{1,2,3}-after.log` runs stopped incomplete too. The December 9 T-6619 verification record reports exits 124/124/124, then 124/1/1 with unrun classes. The returned work in progress `de42adff86` and the draft at tree `86085133358c` give no basis to attribute these December classes to the November reports.

Integration already has the narrower topic fixtures in `57309af876`, a readable lane tip and negative control in `befaa293af`, the hook-name classification in `fec6c694d2`, distinct scratch paths in `0be8db9280`, the shorter map entry in `0fab847fb3` and a fixed clock for the Why fixtures in `9cb633220c`. Reapplying the returned trigger change would weaken T-7913's protection against folding separate defects together.

## Targeted checks on the repair

At `d2b7deb889` 177 of 178 targeted tests passed. The remaining resolver test mocked process creation globally and mistook a preflight hook for an unclaimed agent launch. Commit `4c88a50db` scopes that mock to the pilot's launch and exercises a real `.claude` fixture path. It asserts the lock attempt and zero launches. Runtime launch policy is unchanged.

A second reproduction showed an unrelated timeout defect getting appended to a routing task when `retry.py` came before the retry module in the plugin's net folder. The global replacement left a false shared term, the plugin's net folder. Commit `dee37b4832` removes individual path spans, preserves test selectors and checks both orders in folding and placement. A real routing term still selects the task.

The code in `dee37b4832` passed 140 distinct tests in two offline selections (76 in 141.785 s and 64 in 52.612 s). Matching test names against the December 2 logs confirmed coverage of all 20 failures and errors. The selections also cover the December 9 Why failure and all three captured MASTER.md follow-ups. The baseline ran the full LanePilot class. This rerun focused on its failing cases and claim controls, and added placement coverage. Use isolated fixture directories with network, workers and live models disabled.

```sh
export PYTHONPATH=scripts:plugin/lib:plugin/tests
python3 -B -m unittest test_discovered_fold.Fold test_place.Place
python3 -B -m unittest \
  test_guard.KnownVars.test_every_sampo_option_that_takes_a_command_is_refused_or_exempt \
  test_guard.InterpreterWrites.test_an_uppercase_variable_or_and_chain_before_a_heredoc \
  test_guard.TokenFallback.test_a_cd_the_guard_cannot_name_is_judged_where_bash_may_land \
  test_map_room.MapRoom \
  test_misses_why.Why \
  test_ci_shards.Matrix \
  test_ci_matrix.CiMatrix \
  test_ship.Ship.test_the_repos_ci_skips_every_tower_data_file_but_tests_the_page_code \
  test_lanepilot_trigger.LanePilot.test_report_exception_on_a_nonzero_exit_names_the_exit_and_the_stderr \
  test_lanepilot_trigger.LanePilot.test_a_failed_settle_still_sends_the_lead_its_line \
  test_lanepilot_trigger.LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it \
  test_lanepilot_trigger.LanePilot.test_a_second_run_for_the_same_return_writes_no_second_event \
  test_lanepilot_trigger.LanePilot.test_a_verb_that_is_not_there_yet_stays_quiet \
  test_lanepilot_trigger.LanePilot.test_report_exception_when_the_verb_file_is_missing_names_why_and_logs_on_the_task \
  test_lanepilot_trigger.LanePilot.test_report_queued_after_rounds_is_one_event_and_one_line \
  test_lanepilot_trigger.LanePilot.test_report_the_pilot_runs_as_a_module_and_reports_once \
  test_lanepilot_trigger.LanePilot.test_the_last_json_line_is_the_answer \
  test_lanepilot_trigger.LanePilot.test_resolve_review2_no_claim_recorded_no_claude_started \
  test_lanepilot_trigger.LanePilot.test_resolve_review2_a_start_is_claimed_before_the_spawn_and_a_pilot_dying_in_the_gap_still_holds \
  test_lanepilot_trigger.LanePilot.test_resolve_review_the_claude_pid_is_on_the_brief_while_it_runs \
  test_lanepilot_trigger.LanePilot.test_a_return_whose_lane_tip_is_unreadable_fails_closed_with_no_verb_and_no_stamp \
  test_docs.PluginFiles.test_master_lists_every_lib_module_with_its_own_bullet
test "$(grep -c '^- T-' research/T-6619-ci-sweep.md)" -eq 8
```

## Remaining gates

T-12171 dropped the eight dated alarms on December 9. T-6619 remains planned. No delivery credit or task-state change follows from this review. The integration owner must record `python3 plugin/tests/run.py --shard N/3 --deadline 1380 --timeout 480` for N = 1, 2, 3 on a single final HEAD. Any deadline, missing class or failed test leaves the affected shard open. An unsharded release run has its own result.
