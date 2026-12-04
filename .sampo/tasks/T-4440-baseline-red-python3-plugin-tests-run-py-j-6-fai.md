---
id: T-4440
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: baseline
created: 2026-11-12T06:07:25Z
updated: 2026-11-16T16:40:40Z
trigger: baseline
trigger_key: 2edc6b70c84a3e93
baseline: true
---
# Baseline red: `python3 plugin/tests/run.py -j 6` fails…
## Raw request
> Baseline red: `python3 plugin/tests/run.py -j 6` fails test_cli_speed.ForkServer.test_exit_codes_temp_dir_and_path_match_a_fresh_process, test_guard.DataPythonAfter.test_data_python_ignores_what_runs_after, test_guard.DataTools.test_sed_that_prints_and_docker_s_read_verbs_write_nothing, test_guard.DataTools.test_timing_flags_and_nvidia_smi_write_nothing, test_guard.FrictionFalseBlocks.test_a_pathed_program_is_judged_by_the_file_it_runs, test_guard.FrictionFalseBlocks.test_a_poll_loop_reads_as_its_unrolled_body_would …. Captured by sampo check: the gates are red, so fix this before new work (it may not be this task's doing).
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-12T06:07:25Z created
- 2026-11-16T16:40:40Z dropped: baseline green again: the full check before ship 3b427eb9c (2026-11-16 10:05) ran 10867 tests OK, including the modules this red named (test_cli_speed, test_guard); train 1116d's gate at cd8313e16 also passed
## Follow-ups captured
